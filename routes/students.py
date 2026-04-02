from flask import Blueprint, render_template, session, request, redirect,url_for,flash
from models import Students, Users, db, Applications, Recruitment, Organizations
from sqlalchemy import inspect,or_
from datetime import datetime, timedelta

students_bp = Blueprint('students', __name__, url_prefix='/students')

@students_bp.route('/<user_id>/dashboard/',methods=['POST','GET'])
def student_dashboard(user_id):
    if session.get('user_type') != "student":
        return "Unauthorized", 403
    userid = session.get('user_id')
    user = Users.query.get(userid)
    student=Students.query.filter_by(user_id=userid).first()
    std_id = student.std_id
    applications = Applications.query.filter_by(std_id=std_id).all()
    drives = Recruitment.query.all()
    return render_template('students/student-dashboard.html', drives=drives, user=user, student=student, std_id=std_id, applications=applications)

@students_bp.route('/<user_id>/applied-opportunities')
def applied_opportunities(user_id):
    applications= Applications.query.filter_by(user_id=user_id).all()
    return redirect(url_for('students.student_dashboard')+'#applied-opportunities', user_id=user_id)

@students_bp.route('/<std_id>/profile', methods=['GET', 'POST'])
def view_or_edit(std_id):
    userid = session.get('user_id')
    usertype = session.get('user_type')

    if usertype != 'student':
        return "Unauthorized", 403

    student = Students.query.filter_by(user_id=userid).first()
    if not student or str(student.std_id) != str(std_id):
        return "Unauthorized", 403

    user = Users.query.get(userid)

    if request.method == 'POST':
        student.first_name = request.form.get('first_name')
        student.last_name = request.form.get('last_name')
        student.gender = request.form.get('gender')
        student.enrolled_course = request.form.get('course')
        student.qualifying_year = request.form.get('qualify_year')
        student.cgpa = request.form.get('cgpa')
        student.skills = request.form.get('skills')
        student.about_me = request.form.get('about_me')

        link = request.form.get('profile_pic')
        profile = link.split("/d/")[1].split("/")[0] if link else None
        if profile:
            user.profile_pic = profile

        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('students.student_dashboard', user_id=userid))

    return render_template(
        'students/student-profile.html',
        student=student,
        std_id=std_id,
        user=user,
        can_edit=True
    )

@students_bp.route('/your-applications')
def your_applications():
    user_id = session.get('user_id')
    user_type = session.get('user_type')

    if user_type != 'student':
        flash("Only students can view their applications.", "error")
        return redirect(url_for('students.your_applications'))

    student = Students.query.filter_by(user_id=user_id).first()
    search_query = request.args.get('query', '').strip()

    if search_query:
        applications = [
            app for app in Applications.query.filter_by(std_id=student.std_id).all()
            if search_query.lower() in (app.drive.title or '').lower()
            or search_query.lower() in (app.drive.organization.name or '').lower()
        ]
    else:
        applications = Applications.query.filter_by(std_id=student.std_id).all()

    return render_template(
        'students/student-app.html',
        applications=applications,
        user=Users.query.get(user_id),
        search_query=search_query
    )

@students_bp.route('/explore-organizations')
def explore_organizations():
    if session.get('user_type') == "organization":
        flash('You are not authorized to view this page', 'error')
        return redirect(url_for('organizations.organization_dashboard', user_id=session.get('user_id')))

    search_query = request.args.get('query', '').strip()

    if search_query:
        org = [
            o for o in Organizations.query.all()
            if search_query.lower() in (o.name or '').lower()
            or search_query.lower() in (o.address or '').lower()
        ]
    else:
        org = Organizations.query.all()

    return render_template(
        'students/explore-organizations.html',
        org=org,
        user=Users.query.get(session.get('user_id')),
        search_query=search_query
    )