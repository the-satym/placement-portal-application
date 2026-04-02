


from flask_sqlalchemy import SQLAlchemy
from datetime import datetime,UTC

db= SQLAlchemy()


class Users(db.Model):
    __tablename__ = "users"
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_type = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=True)
    profile_pic = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda :datetime.now(UTC))

    #relationships
    students = db.relationship("Students", backref="user", uselist=False)
    organizations = db.relationship("Organizations", backref="user", uselist=False)
    notifications = db.relationship("Notifications", backref="user", lazy=True)
    blogs = db.relationship("Blogs", backref="user", lazy=True)


class Students (db.Model):
    __tablename__ = "students"
    std_id =db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False, unique=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable= False)
    gender = db.Column(db.String(20), nullable=False)
    enrolled_course = db.Column(db.String(255), nullable=True)
    cgpa = db.Column(db.Float, nullable=True)
    dob = db.Column(db.Date, nullable=False)
    qualifying_year = db.Column(db.Integer, nullable=True)
    last_updated = db.Column(db.DateTime, default=lambda :datetime.now(UTC), onupdate=lambda :datetime.now(UTC))
    about_me = db.Column(db.Text, nullable=True)
    skills = db.Column(db.Text, nullable=True)
    student_status = db.Column(db.Text, default="looking for opportunities")

    #relationships
    applications =db.relationship("Applications", backref="student", lazy=True)
    resumes = db.relationship("Resumes", backref = "student", lazy=True)


class Organizations(db.Model):
    __tablename__= "organizations"
    org_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False, unique=True)
    name =db.Column(db.String(100), nullable=False)
    last_updated = db.Column(db.DateTime, default=lambda :datetime.now(UTC), onupdate=lambda :datetime.now(UTC))
    website = db.Column(db.String(255), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)
    verification_status = db.Column(db.String(100), default="pending")
    hiring_status = db.Column(db.String(100), default="actively hiring")

    #relationships
    recruitment_drives = db.relationship("Recruitment",backref="organization", lazy=True)


class Recruitment(db.Model):
    __tablename__ = "recruitment_drives"
    drive_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    org_id = db.Column(db.Integer, db.ForeignKey("organizations.org_id"),nullable=False,unique=False)
    title =db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    min_cgpa = db.Column(db.Float, nullable=False)
    allowed_branches = db.Column(db.String(255), nullable=True)
    passing_years = db.Column(db.String(255), nullable=True)
    vacancy = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda:datetime.now(UTC))
    last_updated = db.Column(db.DateTime, default=lambda :datetime.now(UTC), onupdate=lambda:datetime.now(UTC))
    drive_deadline = db.Column(db.DateTime, nullable=False)
    drive_status = db.Column(db.String(100), default="open")

    #relationships
    applications = db.relationship("Applications",backref="drive", lazy=True)

class Applications(db.Model):
    __tablename__ = "applications"
    __table_args__ = (db.UniqueConstraint('drive_id', 'std_id',name='unique_application'),)
    app_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    drive_id = db.Column(db.Integer, db.ForeignKey("recruitment_drives.drive_id"), nullable=False, unique=False)
    std_id = db.Column(db.Integer, db.ForeignKey("students.std_id"), nullable=False, unique=False)
    applied_at = db.Column(db.DateTime, default=lambda : datetime.now(UTC))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))
    resume_link = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(100), default="under review")

class Resumes(db.Model):
    __tablename__ = "resumes"
    resume_id= db.Column(db.Integer, primary_key=True, autoincrement=True)
    std_id = db.Column(db.Integer, db.ForeignKey("students.std_id"), nullable=False, unique=False)
    resume_title = db.Column(db.String(255), nullable=False)
    resume_link = db.Column(db.String(255), nullable=False)
    is_primary = db.Column(db.Boolean, default=False)
    last_updated = db.Column(db.DateTime, default=lambda : datetime.now(UTC), onupdate=lambda : datetime.now(UTC))

class Notifications(db.Model):
    __tablename__ = "notifications"
    notice_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False, unique=False)
    message = db.Column(db.Text, nullable=False, default="this is a notification")
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda : datetime.now(UTC))

class Blogs(db.Model):
    __tablename__ = "blogs"
    blog_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False, unique=False)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda : datetime.now(UTC))
    last_updated = db.Column(db.DateTime, default=lambda : datetime.now(UTC), onupdate=lambda : datetime.now(UTC))