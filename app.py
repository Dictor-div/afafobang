"""
=============================================================
 AFAF AJAK OBANG — PROFESSIONAL PORTFOLIO WEBSITE
 Flask + SQLAlchemy + Flask-Login + CKEditor + Logo Upload
=============================================================
"""
import os
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (LoginManager, UserMixin, login_user, logout_user,
                         login_required, current_user)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "afaf-obang-gold-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///site.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "admin_login"
login_manager.login_message = "Please log in to access the admin dashboard."


# =================================================================
# DATABASE MODELS
# =================================================================
class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Service(db.Model):
    __tablename__ = "services"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    icon = db.Column(db.String(80), default="fa-solid fa-star")
    summary = db.Column(db.String(300))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)


class PortfolioItem(db.Model):
    __tablename__ = "portfolio"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(80))
    image_url = db.Column(db.String(300))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)


class Certification(db.Model):
    __tablename__ = "certifications"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    institution = db.Column(db.String(150))
    year = db.Column(db.String(30))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)


class Message(db.Model):
    __tablename__ = "messages"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40))
    organization = db.Column(db.String(150))
    subject = db.Column(db.String(200))
    body = db.Column(db.Text, nullable=False)
    form_type = db.Column(db.String(20), default="contact")
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)


class Setting(db.Model):
    __tablename__ = "settings"
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(60), unique=True, nullable=False)
    value = db.Column(db.Text)


# =================================================================
# DEFAULT CONTENT (from Afaf's CVs)
# =================================================================
DEFAULT_SETTINGS = {
    "site_name": "Afaf Ajak Obang",
    "tagline": "Faith | Purpose | Impact",
    "hero_title": "Afaf Obang",
    "hero_roles": "Business & IT Specialist | Community Development Professional",
    "hero_text": ("Empowering youth, refugees, and vulnerable populations through technology, "
                  "digital tools, and data-driven economic empowerment initiatives in Kakuma and beyond."),
    "footer_about": ("Business & IT specialist and community development professional empowering youth, "
                     "refugees, and vulnerable populations through technology, digital tools and "
                     "data-driven economic empowerment initiatives."),
    "phone": "+254 740 463 198",
    "email": "afafobang40@gmail.com",
    "location": "Kakuma, Kenya",
    "facebook": "https://facebook.com",
    "twitter": "https://x.com",
    "linkedin": "https://linkedin.com",
    "instagram": "https://instagram.com",
    "whatsapp": "https://wa.me/254740463198",
    "logo_filename": "logo.png",
    "logo_version": "1",
}

DEFAULT_SERVICES = [
    dict(title="Video & Image Annotation", icon="fa-solid fa-vector-square",
         summary="Precise boxes, polygons and classification for AI & machine-learning datasets.",
         description="<p>Professional image and video annotation delivered under strict quality guidelines "
                     "for AI training datasets (Humans in the Loop certified).</p>"
                     "<ul><li>Bounding boxes &amp; polygon annotation</li>"
                     "<li>Data labelling, tagging &amp; classification</li>"
                     "<li>Consistency, accuracy &amp; deadline discipline</li></ul>"),
    dict(title="Solar Installation & Maintenance", icon="fa-solid fa-solar-panel",
         summary="Certified solar technician — system sizing, installation, maintenance & field work.",
         description="<p>Certified in solar installation and maintenance (Okapi Green Energy, Toolkit, Atingi). "
                     "Experienced in designing and sizing solar systems, hands-on installation and maintenance.</p>"),
    dict(title="Vocational Training & Facilitation", icon="fa-solid fa-chalkboard-user",
         summary="Learner-centred training design and facilitation for youth and community groups.",
         description="<p>Three+ years facilitating solar and life-skills training for out-of-school youth in "
                     "refugee and host communities — practical demonstrations, mentoring and progress monitoring.</p>"),
    dict(title="Graphic Design", icon="fa-solid fa-palette",
         summary="Branding, layouts and visual content created with a creative, detail-focused eye.",
         description="<p>Trained in visual design principles (Jesuit World Learning). Logos, layouts, branding "
                     "and digital visual content with meticulous attention to detail.</p>"),
    dict(title="Web Design & Development", icon="fa-solid fa-laptop-code",
         summary="Modern, responsive web content grounded in solid visual design principles.",
         description="<p>Web design fundamentals and content creation — clean layouts, readable typography and "
                     "purposeful structure for professional online presence.</p>"),
    dict(title="Digital Marketing & Digital Fluency", icon="fa-solid fa-bullhorn",
         summary="Content labelling, digital tools and online workflows that build digital confidence.",
         description="<p>Certified in digital marketing &amp; digital fluency (Humans in the Loop). Training and "
                     "support for individuals and organisations building digital skills.</p>"),
    dict(title="Community Development & Empowerment", icon="fa-solid fa-hands-holding-circle",
         summary="Data-driven economic empowerment initiatives for youth, refugees & vulnerable populations.",
         description="<p>Community mobilization, youth mentoring and inclusive programme delivery promoting "
                     "teamwork, safety and positive outcomes in multicultural environments.</p>"),
]

DEFAULT_PORTFOLIO = [
    dict(title="Solar Vocational Training Program", category="Training & Facilitation", image_url="",
         description="<p>Planned and facilitated solar installation &amp; maintenance training for out-of-school "
                     "youth at Okapi Green Energy — practical demonstrations, system sizing workshops and field "
                     "supervision for 100+ trainees.</p>"),
    dict(title="AI Training Data Annotation", category="Annotation & Data", image_url="",
         description="<p>Labelled and annotated images and video with boxes &amp; polygons under strict quality "
                     "guidelines for Humans in the Loop — supporting accurate AI and machine-learning systems.</p>"),
    dict(title="Community Mobilization Campaigns", category="Community Development", image_url="",
         description="<p>Mobilized community members across refugee and host communities to participate in "
                     "vocational training programmes, promoting inclusion and teamwork.</p>"),
    dict(title="Brand & Visual Design Projects", category="Graphic Design", image_url="",
         description="<p>Logo, branding and visual content projects — including a personal gold-and-black brand "
                     "identity built on the motto <em>Faith | Purpose | Impact</em>.</p>"),
    dict(title="Website Design & Content", category="Web Design", image_url="",
         description="<p>Web content creation and layout design applying visual design principles learned at "
                     "Jesuit World Learning (St. Joseph).</p>"),
    dict(title="Digital Literacy & Marketing Workshops", category="Training & Facilitation", image_url="",
         description="<p>Delivered digital fluency and digital marketing sessions covering content labelling, "
                     "digital tools and online task workflows.</p>"),
]

DEFAULT_CERTIFICATIONS = [
    dict(title="Trainer of the Trainees", institution="Digitalanta", year="2025"),
    dict(title="How to be an Electrician", institution="Atingi", year="2025"),
    dict(title="Natural Resources Risk & Action Framework", institution="Atingi", year="2025"),
    dict(title="Up-skills Solar Installation & Maintenance", institution="Toolkit", year="2024 – 2025"),
    dict(title="Digital Marketing & Digital Fluency", institution="Humans in the Loop", year="2024"),
    dict(title="Annotating with Boxes & Polygons", institution="Humans in the Loop", year="2024"),
    dict(title="Advanced Computer Skills", institution="Resilience Action International", year="2024"),
    dict(title="Solar Installation & Maintenance", institution="Okapi Green Energy Ltd", year="2023"),
    dict(title="Creative Writing, Graphic & Web Design", institution="Jesuit World Learning (St. Joseph)", year="2023"),
    dict(title="Basic Computer Studies", institution="Don Bosco Training Center", year="2022"),
    dict(title="Kenya Certificate of Secondary Education (KCSE)", institution="Green Light High School", year="2018 – 2021"),
    dict(title="Kenya Certificate of Primary Education (KCPE)", institution="Palotaka Primary School", year="2014 – 2017"),
]


# =================================================================
# HELPERS
# =================================================================
ALLOWED_LOGO_EXTENSIONS = {"png", "jpg", "jpeg", "svg", "webp", "ico"}

ALLOWED_PORTFOLIO_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
PORTFOLIO_IMAGE_DIR = "images/portfolio"


def save_portfolio_image(file):
    """Save uploaded portfolio image, return filename or empty string"""
    if file and file.filename:
        filename = file.filename.lower()
        if "." in filename and filename.rsplit(".", 1)[1] in ALLOWED_PORTFOLIO_EXTENSIONS:
            import uuid
            ext = filename.rsplit(".", 1)[1]
            new_name = f"{uuid.uuid4().hex}.{ext}"
            portfolio_dir = os.path.join(app.static_folder, PORTFOLIO_IMAGE_DIR)
            os.makedirs(portfolio_dir, exist_ok=True)
            file.save(os.path.join(portfolio_dir, new_name))
            return new_name
        else:
            flash("Invalid image type. Use PNG, JPG, WEBP or GIF.", "danger")
    return ""


def delete_portfolio_image(filename):
    """Remove a portfolio image from disk"""
    if filename:
        path = os.path.join(app.static_folder, PORTFOLIO_IMAGE_DIR, filename)
        if os.path.exists(path):
            os.remove(path)


def get_settings():
    settings = dict(DEFAULT_SETTINGS)
    for row in Setting.query.all():
        settings[row.key] = row.value
    return settings


def set_setting(key, value):
    row = Setting.query.filter_by(key=key).first()
    if row:
        row.value = value
    else:
        db.session.add(Setting(key=key, value=value))


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("You do not have permission to access the admin dashboard.", "danger")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated


@app.context_processor
def inject_globals():
    context = {
        "site": get_settings(),
        "year": datetime.now().year,
        "unread_messages": 0,
        "footer_services": Service.query.order_by(Service.id).limit(4).all(),
    }
    if current_user.is_authenticated and current_user.is_admin:
        context["unread_messages"] = Message.query.filter_by(is_read=False).count()
    return context


# =================================================================
# PUBLIC ROUTES
# =================================================================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/about")
def about():
    certifications = Certification.query.order_by(Certification.id).all()
    return render_template("about.html", certifications=certifications)


@app.route("/services")
def services():
    return render_template("services.html", services=Service.query.order_by(Service.id).all())


@app.route("/portfolio")
def portfolio():
    return render_template("portfolio.html", items=PortfolioItem.query.order_by(PortfolioItem.id).all())


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        db.session.add(Message(
            name=request.form["name"].strip(), email=request.form["email"].strip(),
            phone=request.form.get("phone", "").strip(), subject=request.form.get("subject", "").strip(),
            body=request.form["message"].strip(), form_type="contact"))
        db.session.commit()
        flash("Thank you for your message! I will get back to you shortly.", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html")


@app.route("/hire", methods=["GET", "POST"])
def hire():
    if request.method == "POST":
        db.session.add(Message(
            name=request.form["name"].strip(), email=request.form["email"].strip(),
            phone=request.form.get("phone", "").strip(),
            organization=request.form.get("organization", "").strip(),
            subject=request.form.get("subject", "").strip(),
            body=request.form["message"].strip(), form_type="hire"))
        db.session.commit()
        flash("Thank you for your interest in working with me! I will respond within 24 hours.", "success")
        return redirect(url_for("hire"))
    return render_template("hire.html", services=Service.query.order_by(Service.id).all())


# =================================================================
# ADMIN AUTH
# =================================================================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if current_user.is_authenticated:
        return redirect(url_for("admin_dashboard"))
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
        if user and user.check_password(request.form.get("password", "")):
            login_user(user, remember=True)
            flash("Welcome back!", "success")
            return redirect(url_for("admin_dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("admin/login.html")


@app.route("/admin/logout")
@login_required
def admin_logout():
    logout_user()
    flash("You have been securely logged out.", "success")
    return redirect(url_for("admin_login"))


# =================================================================
# ADMIN DASHBOARD
# =================================================================
@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    stats = {
        "services": Service.query.count(),
        "portfolio": PortfolioItem.query.count(),
        "certifications": Certification.query.count(),
        "messages": Message.query.count(),
        "unread_messages": Message.query.filter_by(is_read=False).count(),
        "users": User.query.count(),
    }
    recent_messages = Message.query.order_by(Message.created_at.desc()).limit(6).all()
    return render_template("admin/dashboard.html", stats=stats, recent_messages=recent_messages)


# =================================================================
# ADMIN SERVICES
# =================================================================
@app.route("/admin/services")
@login_required
@admin_required
def admin_services():
    return render_template("admin/services.html", services=Service.query.order_by(Service.id).all())


@app.route("/admin/services/add", methods=["GET", "POST"])
@login_required
@admin_required
def admin_service_add():
    if request.method == "POST":
        db.session.add(Service(
            title=request.form["title"].strip(),
            icon=request.form.get("icon", "").strip() or "fa-solid fa-star",
            summary=request.form.get("summary", "").strip(),
            description=request.form.get("description", "")))
        db.session.commit()
        flash("Service added successfully.", "success")
        return redirect(url_for("admin_services"))
    return render_template("admin/service_form.html", service=None)


@app.route("/admin/services/edit/<int:service_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_service_edit(service_id):
    service = Service.query.get_or_404(service_id)
    if request.method == "POST":
        service.title = request.form["title"].strip()
        service.icon = request.form.get("icon", "").strip() or "fa-solid fa-star"
        service.summary = request.form.get("summary", "").strip()
        service.description = request.form.get("description", "")
        db.session.commit()
        flash("Service updated successfully.", "success")
        return redirect(url_for("admin_services"))
    return render_template("admin/service_form.html", service=service)


@app.route("/admin/services/delete/<int:service_id>", methods=["POST"])
@login_required
@admin_required
def admin_service_delete(service_id):
    db.session.delete(Service.query.get_or_404(service_id))
    db.session.commit()
    flash("Service deleted.", "success")
    return redirect(url_for("admin_services"))


# =================================================================
# ADMIN PORTFOLIO
# =================================================================
@app.route("/admin/portfolio")
@login_required
@admin_required
def admin_portfolio():
    return render_template("admin/portfolio.html", items=PortfolioItem.query.order_by(PortfolioItem.id).all())


@app.route("/admin/portfolio/add", methods=["GET", "POST"])
@login_required
@admin_required
def admin_portfolio_add():
    if request.method == "POST":
        uploaded = save_portfolio_image(request.files.get("image"))
        item = PortfolioItem(
            title=request.form["title"].strip(),
            category=request.form.get("category", "").strip(),
            image_url=uploaded,
            description=request.form.get("description", ""),
        )
        db.session.add(item)
        db.session.commit()
        flash("Portfolio item added successfully.", "success")
        return redirect(url_for("admin_portfolio"))
    return render_template("admin/portfolio_form.html", item=None)


@app.route("/admin/portfolio/edit/<int:item_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_portfolio_edit(item_id):
    item = PortfolioItem.query.get_or_404(item_id)
    if request.method == "POST":
        item.title = request.form["title"].strip()
        item.category = request.form.get("category", "").strip()
        item.description = request.form.get("description", "")

        # Handle new image upload
        new_image = save_portfolio_image(request.files.get("image"))
        if new_image:
            delete_portfolio_image(item.image_url)  # remove old
            item.image_url = new_image
        elif request.form.get("remove_image") == "on":
            delete_portfolio_image(item.image_url)
            item.image_url = ""

        db.session.commit()
        flash("Portfolio item updated successfully.", "success")
        return redirect(url_for("admin_portfolio"))
    return render_template("admin/portfolio_form.html", item=item)


@app.route("/admin/portfolio/delete/<int:item_id>", methods=["POST"])
@login_required
@admin_required
def admin_portfolio_delete(item_id):
    item = PortfolioItem.query.get_or_404(item_id)
    delete_portfolio_image(item.image_url)
    db.session.delete(item)
    db.session.commit()
    flash("Portfolio item deleted.", "success")
    return redirect(url_for("admin_portfolio"))


# =================================================================
# ADMIN CERTIFICATIONS
# =================================================================
@app.route("/admin/certifications")
@login_required
@admin_required
def admin_certifications():
    return render_template("admin/certifications.html",
                           certifications=Certification.query.order_by(Certification.id).all())


@app.route("/admin/certifications/add", methods=["GET", "POST"])
@login_required
@admin_required
def admin_cert_add():
    if request.method == "POST":
        db.session.add(Certification(
            title=request.form["title"].strip(),
            institution=request.form.get("institution", "").strip(),
            year=request.form.get("year", "").strip(),
            description=request.form.get("description", "")))
        db.session.commit()
        flash("Certification added successfully.", "success")
        return redirect(url_for("admin_certifications"))
    return render_template("admin/cert_form.html", certification=None)


@app.route("/admin/certifications/edit/<int:cert_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_cert_edit(cert_id):
    certification = Certification.query.get_or_404(cert_id)
    if request.method == "POST":
        certification.title = request.form["title"].strip()
        certification.institution = request.form.get("institution", "").strip()
        certification.year = request.form.get("year", "").strip()
        certification.description = request.form.get("description", "")
        db.session.commit()
        flash("Certification updated successfully.", "success")
        return redirect(url_for("admin_certifications"))
    return render_template("admin/cert_form.html", certification=certification)


@app.route("/admin/certifications/delete/<int:cert_id>", methods=["POST"])
@login_required
@admin_required
def admin_cert_delete(cert_id):
    db.session.delete(Certification.query.get_or_404(cert_id))
    db.session.commit()
    flash("Certification deleted.", "success")
    return redirect(url_for("admin_certifications"))


# =================================================================
# ADMIN MESSAGES
# =================================================================
@app.route("/admin/messages")
@login_required
@admin_required
def admin_messages():
    filter_type = request.args.get("type", "all")
    query = Message.query.order_by(Message.created_at.desc())
    if filter_type in ("contact", "hire"):
        query = query.filter_by(form_type=filter_type)
    return render_template("admin/messages.html", messages=query.all(), filter_type=filter_type)


@app.route("/admin/messages/<int:message_id>")
@login_required
@admin_required
def admin_message_view(message_id):
    message = Message.query.get_or_404(message_id)
    if not message.is_read:
        message.is_read = True
        db.session.commit()
    return render_template("admin/message_view.html", message=message)


@app.route("/admin/messages/delete/<int:message_id>", methods=["POST"])
@login_required
@admin_required
def admin_message_delete(message_id):
    db.session.delete(Message.query.get_or_404(message_id))
    db.session.commit()
    flash("Message deleted.", "success")
    return redirect(url_for("admin_messages"))


# =================================================================
# ADMIN USERS
# =================================================================
@app.route("/admin/users")
@login_required
@admin_required
def admin_users():
    return render_template("admin/users.html", users=User.query.order_by(User.id).all())


@app.route("/admin/users/add", methods=["GET", "POST"])
@login_required
@admin_required
def admin_user_add():
    if request.method == "POST":
        username = request.form["username"].strip()
        if User.query.filter_by(username=username).first():
            flash("Username already exists.", "danger")
        elif not request.form.get("password"):
            flash("Password is required for new users.", "danger")
        else:
            user = User(username=username, email=request.form["email"].strip(),
                        is_admin="is_admin" in request.form)
            user.set_password(request.form["password"])
            db.session.add(user)
            db.session.commit()
            flash("User created successfully.", "success")
            return redirect(url_for("admin_users"))
    return render_template("admin/user_form.html", user=None)


@app.route("/admin/users/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_user_edit(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == "POST":
        user.username = request.form["username"].strip()
        user.email = request.form["email"].strip()
        user.is_admin = "is_admin" in request.form
        if request.form.get("password"):
            user.set_password(request.form["password"])
        db.session.commit()
        flash("User updated successfully.", "success")
        return redirect(url_for("admin_users"))
    return render_template("admin/user_form.html", user=user)


@app.route("/admin/users/delete/<int:user_id>", methods=["POST"])
@login_required
@admin_required
def admin_user_delete(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot delete your own account.", "danger")
    elif user.is_admin and User.query.filter_by(is_admin=True).count() <= 1:
        flash("Cannot delete the last administrator.", "danger")
    else:
        db.session.delete(user)
        db.session.commit()
        flash("User deleted.", "success")
    return redirect(url_for("admin_users"))


# =================================================================
# ADMIN SETTINGS + LOGO UPLOAD
# =================================================================
@app.route("/admin/settings", methods=["GET", "POST"])
@login_required
@admin_required
def admin_settings():
    if request.method == "POST":
        # ---- LOGO UPLOAD ----
        logo_file = request.files.get("logo")
        if logo_file and logo_file.filename:
            filename = logo_file.filename.lower()
            if "." in filename and filename.rsplit(".", 1)[1] in ALLOWED_LOGO_EXTENSIONS:
                ext = filename.rsplit(".", 1)[1]
                new_name = "site_logo." + ext
                images_dir = os.path.join(app.static_folder, "images")
                os.makedirs(images_dir, exist_ok=True)
                for old_ext in ALLOWED_LOGO_EXTENSIONS:
                    old_path = os.path.join(images_dir, "site_logo." + old_ext)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                logo_file.save(os.path.join(images_dir, new_name))
                set_setting("logo_filename", new_name)
                set_setting("logo_version", str(int(datetime.now().timestamp())))
                flash("Logo uploaded successfully!", "success")
            else:
                flash("Invalid logo file. Use PNG, JPG, SVG, WEBP or ICO.", "danger")

        # ---- TEXT SETTINGS ----
        for key in DEFAULT_SETTINGS:
            if key in ("logo_filename", "logo_version"):
                continue
            set_setting(key, request.form.get(key, ""))

        db.session.commit()
        flash("Website settings saved successfully.", "success")
        return redirect(url_for("admin_settings"))
    return render_template("admin/settings.html", settings=get_settings())


# =================================================================
# DATABASE SEEDING + RUN
# =================================================================
def seed_database():
    db.create_all()
    if not User.query.first():
        admin = User(username="admin", email=DEFAULT_SETTINGS["email"], is_admin=True)
        admin.set_password("admin123")
        db.session.add(admin)
    if not Service.query.first():
        db.session.add_all([Service(**s) for s in DEFAULT_SERVICES])
    if not PortfolioItem.query.first():
        db.session.add_all([PortfolioItem(**p) for p in DEFAULT_PORTFOLIO])
    if not Certification.query.first():
        db.session.add_all([Certification(**c) for c in DEFAULT_CERTIFICATIONS])
    db.session.commit()


with app.app_context():
    seed_database()


if __name__ == "__main__":
    app.run(debug=True)