from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


# -----------------------------
# Admin Table
# -----------------------------
class Admin(UserMixin, db.Model):

    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(50), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

# -----------------------------
# Projects Table
# -----------------------------
class Project(db.Model):

    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(150), nullable=False)

    description = db.Column(db.Text)

    location = db.Column(db.String(150))

    material = db.Column(db.String(100))

    year = db.Column(db.String(20))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    images = db.relationship(
        "ProjectImage",
        backref="project",
        cascade="all, delete-orphan",
        lazy=True
    )

    pdf = db.relationship(
        "ProjectPDF",
        backref="project",
        cascade="all, delete-orphan",
        uselist=False
    )


# -----------------------------
# Project Images
# -----------------------------
class ProjectImage(db.Model):

    __tablename__ = "project_images"

    id = db.Column(db.Integer, primary_key=True)

    filename = db.Column(db.String(255), nullable=False)

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id"),
        nullable=False
    )


# -----------------------------
# Project PDF
# -----------------------------
class ProjectPDF(db.Model):

    __tablename__ = "project_pdfs"

    id = db.Column(db.Integer, primary_key=True)

    filename = db.Column(db.String(255))

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id"),
        nullable=False
    )
# -----------------------------
# Testimonials
# -----------------------------
class Testimonial(db.Model):

    __tablename__ = "testimonials"

    id = db.Column(db.Integer, primary_key=True)

    customer_name = db.Column(db.String(100))

    location = db.Column(db.String(100))

    rating = db.Column(db.Integer)

    review = db.Column(db.Text)


# -----------------------------
# Customer Enquiries
# -----------------------------
class Enquiry(db.Model):

    __tablename__ = "enquiries"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    phone = db.Column(db.String(20))

    email = db.Column(db.String(100))

    message = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)



    from datetime import datetime

class Pricing(db.Model):
    __tablename__ = "pricing"

    id = db.Column(db.Integer, primary_key=True)

    product_type = db.Column(db.String(100), nullable=False)
    material = db.Column(db.String(100), nullable=False)

    material_cost = db.Column(db.Float, nullable=False)
    fabrication_cost = db.Column(db.Float, nullable=False)
    painting_cost = db.Column(db.Float, nullable=False)
    installation_cost = db.Column(db.Float, nullable=False)

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    @property
    def total_rate(self):
        return (
            self.material_cost +
            self.fabrication_cost +
            self.painting_cost +
            self.installation_cost
        )
    
    