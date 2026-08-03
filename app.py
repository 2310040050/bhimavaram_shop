from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required
)
from io import BytesIO
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER


from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from models import (
    db,
    Admin,
    Project,
    ProjectImage,
    ProjectPDF,
    Testimonial,
    Enquiry,
    Pricing
)

import os

# =====================================================
# APP CONFIGURATION
# =====================================================

app = Flask(__name__)

app.config["SECRET_KEY"] = "bhagya_lakshmi_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["UPLOAD_FOLDER"] = "static/uploads"

app.config["IMAGE_FOLDER"] = "static/uploads/images"

app.config["PDF_FOLDER"] = "static/uploads/pdfs"

db.init_app(app)

# =====================================================
# LOGIN MANAGER
# =====================================================

login_manager = LoginManager()

login_manager.login_view = "login"

login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


# =====================================================
# CREATE DATABASE
# =====================================================
import os

if Admin.query.count() == 0:

    admin = Admin(
        username=os.getenv("ADMIN_USERNAME"),
        password=generate_password_hash(
            os.getenv("ADMIN_PASSWORD")
        )
    )

    db.session.add(admin)
    db.session.commit()
 # =====================================================
# HOME
# =====================================================
@app.route("/")
def home():

    print("=" * 60)
    print("Projects Count:", Project.query.count())

    projects = Project.query.order_by(
        Project.created_at.desc()
    ).all()

    print("Projects List:", projects)

    testimonials = Testimonial.query.order_by(
        Testimonial.id.desc()
    ).limit(6).all()

    print("Testimonials Count:", len(testimonials))
    print("=" * 60)

    return render_template(
        "index.html",
        projects=projects,
        testimonials=testimonials
    )
# =====================================================
# LOGIN
# =====================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        admin = Admin.query.filter_by(username=username).first()

        if admin and check_password_hash(admin.password, password):

            login_user(admin)

            flash("Login Successful!")

            return redirect(url_for("dashboard"))

        flash("Invalid Username or Password!")

    return render_template("login.html")


# =====================================================
# DASHBOARD
# =====================================================

@app.route("/dashboard")
@login_required
def dashboard():

    total_projects = Project.query.count()
    total_testimonials = Testimonial.query.count()
    total_enquiries = Enquiry.query.count()

    return render_template(
        "dashboard.html",
        total_projects=total_projects,
        total_testimonials=total_testimonials,
        total_enquiries=total_enquiries
    )


# =====================================================
# LOGOUT
# =====================================================

@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Logged Out Successfully!")

    return redirect(url_for("login"))
# =====================================================
# ADD PROJECT
# =====================================================

@app.route("/add-project", methods=["GET", "POST"])
@login_required
def add_project():

    if request.method == "POST":

        title = request.form.get("title")
        location = request.form.get("location")
        material = request.form.get("material")
        year = request.form.get("year")
        description = request.form.get("description")

        project = Project(
            title=title,
            description=description,
            location=location,
            material=material,
            year=year
        )

        db.session.add(project)
        db.session.commit()

        # -----------------------
        # Upload Images
        # -----------------------

        images = request.files.getlist("images")

        if len(images) > 20:

            flash("Maximum 20 images allowed.")

            return redirect(url_for("add_project"))

        for image in images:

            if image and image.filename:

                filename = secure_filename(image.filename)

                image.save(
                    os.path.join(
                        app.config["IMAGE_FOLDER"],
                        filename
                    )
                )

                db.session.add(
                    ProjectImage(
                        filename=filename,
                        project_id=project.id
                    )
                )

        # -----------------------
        # Upload PDF
        # -----------------------

        pdf = request.files.get("pdf")

        if pdf and pdf.filename:

            pdf_name = secure_filename(pdf.filename)

            pdf.save(
                os.path.join(
                    app.config["PDF_FOLDER"],
                    pdf_name
                )
            )

            db.session.add(
                ProjectPDF(
                    filename=pdf_name,
                    project_id=project.id
                )
            )

        db.session.commit()

        flash("Project Added Successfully!")

        return redirect(url_for("manage_projects"))

    return render_template("add_project.html")
# =====================================================
# MANAGE PROJECTS
# =====================================================

@app.route("/manage-projects")
@login_required
def manage_projects():

    projects = Project.query.order_by(
        Project.created_at.desc()
    ).all()

    return render_template(
        "manage_projects.html",
        projects=projects
    )

# =====================================================
# EDIT PROJECT
# =====================================================

@app.route("/edit-project/<int:id>", methods=["GET", "POST"])
@login_required
def edit_project(id):

    project = Project.query.get_or_404(id)

    if request.method == "POST":

        project.title = request.form.get("title")
        project.location = request.form.get("location")
        project.material = request.form.get("material")
        project.year = request.form.get("year")
        project.description = request.form.get("description")

        # -------------------------
        # Replace Images
        # -------------------------

        images = request.files.getlist("images")

        if images and images[0].filename:

            for img in project.images:

                file_path = os.path.join(
                    app.config["IMAGE_FOLDER"],
                    img.filename
                )

                if os.path.exists(file_path):
                    os.remove(file_path)

                db.session.delete(img)

            for image in images:

                if image.filename:

                    filename = secure_filename(image.filename)

                    image.save(
                        os.path.join(
                            app.config["IMAGE_FOLDER"],
                            filename
                        )
                    )

                    db.session.add(
                        ProjectImage(
                            filename=filename,
                            project_id=project.id
                        )
                    )

        # -------------------------
        # Replace PDF
        # -------------------------

        pdf = request.files.get("pdf")

        if pdf and pdf.filename:

            if project.pdf:

                old_pdf = os.path.join(
                    app.config["PDF_FOLDER"],
                    project.pdf.filename
                )

                if os.path.exists(old_pdf):
                    os.remove(old_pdf)

                db.session.delete(project.pdf)

            pdf_name = secure_filename(pdf.filename)

            pdf.save(
                os.path.join(
                    app.config["PDF_FOLDER"],
                    pdf_name
                )
            )

            db.session.add(
                ProjectPDF(
                    filename=pdf_name,
                    project_id=project.id
                )
            )

        db.session.commit()

        flash("Project Updated Successfully!")

        return redirect(url_for("manage_projects"))

    return render_template(
        "edit_project.html",
        project=project
    )
# =====================================================
# DELETE PROJECT
# =====================================================
@app.route("/delete-project/<int:id>")
@login_required
def delete_project(id):

    project = Project.query.get_or_404(id)

    # Delete Images
    for img in project.images:

        path = os.path.join(
            app.config["IMAGE_FOLDER"],
            img.filename
        )

        if os.path.exists(path):
            os.remove(path)

        db.session.delete(img)

    # Delete PDF
    if project.pdf:

        path = os.path.join(
            app.config["PDF_FOLDER"],
            project.pdf.filename
        )

        if os.path.exists(path):
            os.remove(path)

        db.session.delete(project.pdf)

    db.session.delete(project)

    db.session.commit()

    flash("Project Deleted Successfully!")

    return redirect(url_for("manage_projects"))


# =====================================================
# ADD TESTIMONIAL
# =====================================================

@app.route("/add-testimonial", methods=["GET", "POST"])
@login_required
def add_testimonial():

    if request.method == "POST":

        testimonial = Testimonial(
            customer_name=request.form.get("customer_name"),
            location=request.form.get("location"),
            rating=int(request.form.get("rating")),
            review=request.form.get("review")
        )

        db.session.add(testimonial)
        db.session.commit()

        flash("Testimonial Added Successfully!")

        return redirect(url_for("manage_testimonials"))

    return render_template("add_testimonial.html")

# =====================================================
# MANAGE TESTIMONIALS
# =====================================================

@app.route("/manage-testimonials")
@login_required
def manage_testimonials():

    testimonials = Testimonial.query.order_by(Testimonial.id.desc()).all()

    return render_template(
        "manage_testimonials.html",
        testimonials=testimonials
    )

# =====================================================
# EDIT TESTIMONIAL
# =====================================================

@app.route("/edit-testimonial/<int:id>", methods=["GET", "POST"])
@login_required
def edit_testimonial(id):

    testimonial = Testimonial.query.get_or_404(id)

    if request.method == "POST":

        testimonial.customer_name = request.form.get("customer_name")
        testimonial.location = request.form.get("location")
        testimonial.rating = int(request.form.get("rating"))
        testimonial.review = request.form.get("review")

        db.session.commit()

        flash("Testimonial Updated Successfully!")

        return redirect(url_for("manage_testimonials"))

    return render_template(
        "edit_testimonial.html",
        testimonial=testimonial
    )

# =====================================================
# DELETE TESTIMONIAL
# =====================================================

@app.route("/delete-testimonial/<int:id>")
@login_required
def delete_testimonial(id):

    testimonial = Testimonial.query.get_or_404(id)

    db.session.delete(testimonial)
    db.session.commit()

    flash("Testimonial Deleted Successfully!")

    return redirect(url_for("manage_testimonials"))

# =====================================================
# MANAGE ENQUIRIES
# =====================================================

@app.route("/manage-enquiries")
@login_required
def manage_enquiries():

    enquiries = Enquiry.query.order_by(
        Enquiry.created_at.desc()
    ).all()

    return render_template(
        "manage_enquiries.html",
        enquiries=enquiries
    )

# =====================================================
# DELETE ENQUIRY
# =====================================================

@app.route("/delete-enquiry/<int:id>")
@login_required
def delete_enquiry(id):

    enquiry = Enquiry.query.get_or_404(id)

    db.session.delete(enquiry)
    db.session.commit()

    flash("Enquiry Deleted Successfully!")

    return redirect(url_for("manage_enquiries"))
# =====================================================
# MANAGE PRICES
# =====================================================
@app.route("/manage-prices")
@login_required
def manage_prices():

    prices = Pricing.query.order_by(
        Pricing.product_type.asc()
    ).all()

    return render_template(
        "manage_prices.html",
        prices=prices
    )

# =====================================================
# ADD PRICE 
# =====================================================

@app.route("/add-price", methods=["GET", "POST"])
@login_required
def add_price():

    if request.method == "POST":

        price = Pricing(

            product_type=request.form["product_type"],

            material=request.form["material"],

            material_cost=float(request.form["material_cost"]),

            fabrication_cost=float(request.form["fabrication_cost"]),

            painting_cost=float(request.form["painting_cost"]),

            installation_cost=float(request.form["installation_cost"])

        )

        db.session.add(price)

        db.session.commit()

        flash("Price Added Successfully")

        return redirect(url_for("manage_prices"))

    return render_template("add_price.html")

# =====================================================
# EDIT PRICE
# =====================================================

@app.route("/edit-price/<int:id>", methods=["GET", "POST"])
@login_required
def edit_price(id):

    price = Pricing.query.get_or_404(id)

    if request.method == "POST":

        price.product_type = request.form["product_type"]

        price.material = request.form["material"]

        price.material_cost = float(request.form["material_cost"])

        price.fabrication_cost = float(request.form["fabrication_cost"])

        price.painting_cost = float(request.form["painting_cost"])

        price.installation_cost = float(request.form["installation_cost"])

        db.session.commit()

        flash("Price Updated Successfully")

        return redirect(url_for("manage_prices"))

    return render_template(
        "edit_price.html",
        price=price
    )

# =====================================================
# DELETE PRICE
# =====================================================

@app.route("/delete-price/<int:id>")
@login_required
def delete_price(id):

    price = Pricing.query.get_or_404(id)

    db.session.delete(price)

    db.session.commit()

    flash("Price Deleted Successfully")

    return redirect(url_for("manage_prices"))
from flask import jsonify

# =====================================================
# AI ESTIMATE API
# =====================================================

@app.route("/api/calculate-estimate", methods=["POST"])
def calculate_estimate():

    data = request.get_json()
    print("=" * 40)
    print(data)
    print("=" * 40)


    product = data.get("product")
    material = data.get("material")

    print("Product:", product)
    print("Material:", material)


    width = float(data.get("width", 0))
    height = float(data.get("height", 0))
    quantity = int(data.get("quantity", 1))

    price = Pricing.query.filter_by(
        product_type=product,
        material=material
    ).first()

    if not price:

        return jsonify({
            "success": False,
            "message": "Pricing not found"
        })

    area = width * height * quantity

    material_total = area * price.material_cost

    fabrication_total = area * price.fabrication_cost

    painting_total = area * price.painting_cost

    installation_total = area * price.installation_cost

    subtotal = (
        material_total +
        fabrication_total +
        painting_total +
        installation_total
    )

    return jsonify({

        "success": True,

        "area": round(area,2),

        "material_cost": round(material_total,2),

        "fabrication_cost": round(fabrication_total,2),

        "painting_cost": round(painting_total,2),

        "installation_cost": round(installation_total,2),

        "grand_total": round(subtotal,2)

    })

    # =====================================================
# DOWNLOAD ESTIMATE PDF
# =====================================================

@app.route("/download-estimate", methods=["POST"])
def download_estimate():

    data = request.get_json()

    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    title = styles["Heading1"]
    title.alignment = TA_CENTER

    elements = []

    elements.append(
        Paragraph("Bhagya Lakshmi Iron Design Works", title)
    )

    elements.append(
        Paragraph("<br/>Estimate Quotation<br/><br/>", styles["Heading2"])
    )

    table_data = [

        ["Product", data.get("product", "")],

        ["Material", data.get("material", "")],

        ["Width", f"{data.get('width', '')} ft"],

        ["Height", f"{data.get('height', '')} ft"],

        ["Quantity", data.get("quantity", "")],

        ["Area", data.get("area", "")],

        ["Material Cost", f"₹ {data.get('material_cost', 0)}"],

        ["Fabrication Cost", f"₹ {data.get('fabrication_cost', 0)}"],

        ["Painting Cost", f"₹ {data.get('painting_cost', 0)}"],

        ["Installation Cost", f"₹ {data.get('installation_cost', 0)}"],

        ["Grand Total", f"₹ {data.get('grand_total', 0)}"]

    ]

    table = Table(table_data, colWidths=[180, 220])

    table.setStyle(TableStyle([

        ("BACKGROUND",(0,0),(-1,0),colors.orange),

        ("GRID",(0,0),(-1,-1),1,colors.grey),

        ("BACKGROUND",(0,0),(0,-1),colors.HexColor("#f3f4f6")),

        ("TEXTCOLOR",(0,0),(-1,-1),colors.black),

        ("BOTTOMPADDING",(0,0),(-1,-1),10),

        ("TOPPADDING",(0,0),(-1,-1),10)

    ]))

    elements.append(table)

    elements.append(
        Paragraph("<br/><br/>Thank you for choosing Bhagya Lakshmi Iron Design Works.", styles["Normal"])
    )

    doc.build(elements)

    buffer.seek(0)

    return send_file(

        buffer,

        as_attachment=True,

        download_name="Estimate.pdf",

        mimetype="application/pdf"

    )


# =====================================================
# RUN APPLICATION
# =====================================================
if __name__ == "__main__":

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["IMAGE_FOLDER"], exist_ok=True)
    os.makedirs(app.config["PDF_FOLDER"], exist_ok=True)

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
