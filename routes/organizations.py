from distutils.msvc9compiler import query_vcvarsall
from sys import stdin

from flask import Blueprint, render_template,flash, session,request,redirect,url_for
from sqlalchemy import inspect, or_
from models import Users, Organizations, Recruitment, db, Applications, Students
from routes import students_bp
from routes.auth import organization_signup
from datetime import datetime, timedelta

organizations_bp = Blueprint('organizations', __name__, url_prefix='/organizations')

@organizations_bp.route('/<user_id>/organization-dashboard', methods=['POST','GET'])
def organization_dashboard(user_id):
    if session.get('user_type') != "organization":
        return "Unauthorized", 403
    userid= session.get('user_id')
    user_type= session.get('user_type')
    user = Users.query.get(userid)
    org= Organizations.query.filter_by(user_id=userid).first()
    org_id=org.org_id
    drives= Recruitment.query.filter_by(org_id=org_id).all()
    drive_ids = [drive.drive_id for drive in drives]
    applications = Applications.query.filter(Applications.drive_id.in_(drive_ids)).all()
    return render_template('organization/organization-dashboard.html', drives=drives, user=user, app=applications, user_type=user_type, org=org, orgid=org_id)

@organizations_bp.route('/<org_id>/profile', methods=['GET', 'POST'])
def view_or_edit(org_id):
    userid = session.get('user_id')
    usertype = session.get('user_type')

    if usertype != 'organization':
        return "Unauthorized", 403

    org = Organizations.query.filter_by(user_id=userid).first()
    if not org or str(org.org_id) != str(org_id):
        return "Unauthorized", 403

    user = Users.query.get(userid)

    if request.method == 'POST':
        org.name = request.form.get('name')
        org.website = request.form.get('website')
        org.description = request.form.get('description')
        org.address = request.form.get('address')
        org.hiring_status = request.form.get('hiring_status')

        link = request.form.get('profile_pic')
        profile = link.split("/d/")[1].split("/")[0] if link else None
        if profile:
            user.profile_pic = profile

        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('organizations.organization_dashboard', user_id=userid))

    return render_template(
        'organization/organization-profile.html',
        org=org,
        user=user,
        can_edit=True
    )

@organizations_bp.route('/manage_applications', methods=['GET', 'POST'])
def manage_applications():
    user_id = session.get('user_id')
    user_type = session.get('user_type')

    if user_type not in ['organization', 'super-admin']:
        return "Unauthorized", 403

    org = Organizations.query.filter_by(user_id=user_id).first()

    if request.method == 'POST':
        app_id = request.form.get('app_id')
        new_status = request.form.get('status')

        if not app_id or not new_status:
            flash('Invalid request.', 'danger')
            return redirect(url_for('organizations.manage_applications'))

        application = Applications.query.get(int(app_id))

        if application and application.drive.org_id == org.org_id:
            application.application_status = new_status
            if new_status == "approved":
                student = Students.query.filter_by(std_id=application.std_id).first()
                if student:
                    student.student_status = "placed"
                    application.status= "approved"
            elif new_status  =="rejected":
                student = Students.query.filter_by(std_id=application.std_id).first()
                if student:
                    student.student_status = "looking for opportunities"
                    application.status= "rejected"
            db.session.commit()
            flash('Application status updated successfully.', 'success')
        else:
            flash('Application not found or unauthorized.', 'danger')

        return redirect(url_for('organizations.manage_applications'))

    # GET — load applications
    all_drives = Recruitment.query.filter_by(org_id=org.org_id).all()
    drive_ids = [drive.drive_id for drive in all_drives]
    query = request.args.get('query', '').strip()

    if query:
        applications = [
            app for app in Applications.query.filter(
                Applications.drive_id.in_(drive_ids)
            ).all()
            if query.lower() in (app.student.first_name or '').lower()
            or query.lower() in (app.student.user.email or '').lower()
            or query.lower() in (app.status or '').lower()
        ]
    else:
        applications = Applications.query.filter(
            Applications.drive_id.in_(drive_ids)
        ).all()
    return render_template(
        'organization/manage-app.html',
        applications=applications,
        query=query,
        user=Users.query.get(user_id)
    )

@organizations_bp.route('manage_drives', methods=['GET','POST'])
def manage_drives():
    user_id= session.get('user_id')
    user_type= session.get('user_type')
    user = Users.query.get(user_id)

    org = user.organizations
    org_drives = []
    if user_type not in ['organization', 'super-admin']:
        return "Unauthorized", 403

    today = datetime.now() - timedelta(days=30)
    drives = Recruitment.query.filter(or_(Recruitment.drive_status == "open", Recruitment.created_at >= today)).all()

    query = (request.form.get('query') or request.args.get('query') or '').strip()
    if query:
        org_drives = Recruitment.query.filter_by(org_id=org.org_id).filter(or_(Recruitment.title.ilike(f'%{query}%'), Recruitment.description.ilike(f'%{query}%'))).all()
    else:
        org_drives = Recruitment.query.filter_by(org_id=org.org_id).all()
    return render_template('organization/manage-drive.html', user = Users.query.get(user_id), org_drives=org_drives, drives=drives)
