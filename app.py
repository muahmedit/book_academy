import os
from flask import Flask, flash, redirect, render_template, request, url_for
from sqlalchemy.exc import IntegrityError
from data_models import db, Author, Book

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{os.path.join(basedir, 'data', 'library.sqlite')}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-library-secret-key")

db.init_app(app)


@app.route("/", methods=["GET"])
def home():
    sort_by = request.args.get("sort", "title")
    search_query = request.args.get("search", "").strip()

    query = Book.query

    if search_query:
        query = query.filter(Book.title.ilike(f"%{search_query}%"))

    if sort_by == "author":
        sort_by = "author"
        books = (
            query.join(Author)
            .order_by(Author.name.asc(), Book.title.asc())
            .all()
        )
    else:
        sort_by = "title"
        books = query.order_by(Book.title.asc()).all()

    return render_template(
        "home.html",
        books=books,
        current_sort=sort_by,
        search_query=search_query,
    )


@app.route("/add_author", methods=["GET", "POST"])
def add_author():
    message = None
    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        birth_date = request.form.get("birth_date", "").strip() or None
        date_of_death = request.form.get("date_of_death", "").strip() or None

        if not name:
            error = "Author name is required."
        else:
            new_author = Author(
                name=name,
                birth_date=birth_date,
                date_of_death=date_of_death,
            )
            db.session.add(new_author)
            db.session.commit()
            message = f"Author '{new_author.name}' added successfully."

    return render_template("add_author.html", message=message, error=error)


@app.route("/add_book", methods=["GET", "POST"])
def add_book():
    authors = Author.query.order_by(Author.name.asc()).all()
    message = None
    error = None

    if request.method == "POST":
        isbn = request.form.get("isbn", "").strip()
        title = request.form.get("title", "").strip()
        publication_year_raw = request.form.get("publication_year", "").strip()
        author_id_raw = request.form.get("author_id", "").strip()

        publication_year = int(publication_year_raw) if publication_year_raw else None
        author_id = int(author_id_raw) if author_id_raw else None

        if not isbn or not title or not author_id:
            error = "ISBN, title, and author are required."
        else:
            new_book = Book(
                isbn=isbn,
                title=title,
                publication_year=publication_year,
                author_id=author_id,
            )
            try:
                db.session.add(new_book)
                db.session.commit()
                message = f"Book '{new_book.title}' added successfully."
            except IntegrityError:
                db.session.rollback()
                error = f"A book with ISBN '{isbn}' already exists."

    return render_template(
        "add_book.html",
        authors=authors,
        message=message,
        error=error,
    )


@app.route("/book/<int:book_id>/delete", methods=["POST"])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    author = book.author
    book_title = book.title

    db.session.delete(book)
    db.session.flush()

    remaining_books = Book.query.filter_by(author_id=author.id).count()
    author_deleted = False
    if remaining_books == 0:
        db.session.delete(author)
        author_deleted = True

    db.session.commit()

    if author_deleted:
        flash(
            f"Book '{book_title}' and orphan author '{author.name}' were deleted."
        )
    else:
        flash(f"Book '{book_title}' was deleted.")

    return redirect(url_for("home"))


if __name__ == "__main__":
    # Uncomment once if tables have not been created yet:
    # with app.app_context():
    #     db.create_all()

    app.run(debug=True)