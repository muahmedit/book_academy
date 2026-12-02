from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Author(db.Model):
    __tablename__ = "authors"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(120), nullable=False)
    birth_date = db.Column(db.String(30), nullable=True)
    date_of_death = db.Column(db.String(30), nullable=True)

    books = db.relationship("Book", backref="author", lazy=True)

    def __repr__(self) -> str:
        return f"<Author(id={self.id}, name={self.name!r})>"

    def __str__(self) -> str:
        return self.name


class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    isbn = db.Column(db.String(20), nullable=False, unique=True)
    title = db.Column(db.String(200), nullable=False)
    publication_year = db.Column(db.Integer, nullable=True)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id"), nullable=False)

    def __repr__(self) -> str:
        return (
            f"<Book(id={self.id}, title={self.title!r}, "
            f"isbn={self.isbn!r}, author_id={self.author_id})>"
        )

    def __str__(self) -> str:
        year = f" ({self.publication_year})" if self.publication_year else ""
        return f"{self.title}{year}"