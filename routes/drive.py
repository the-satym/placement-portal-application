from datetime import datetime
from models import Users, Recruitment, Organizations,db
from flask import Blueprint, render_template, request, session, redirect,url_for,flash
from sqlalchemy import inspect
drive_bp = Blueprint('drive', __name__,url_prefix='/drive')
@drive_bp.route('/add_new_drive', methods=['POST', 'GET'])
def add_new_drive():
    userid = session.get('user_id')
    usertype = session.get('user_type')

    if usertype not in ['organization', 'super-admin']:
        return 'Unauthorized', 403

    org = Organizations.query.filter_by(user_id=userid).first()

    # Profile completion check — update fields to match your model
    if not all([org.name, org.address, org.website, org.description]):
        flash("Please complete your organization profile before adding a drive.", "warning")
        return redirect(url_for('organizations.view_or_edit', org_id=org.org_id))

    # Verification check
    if org.verification_status != "verified":
        flash("Your organization is not verified yet. Please wait for verification before adding a drive.", "error")
        return redirect(url_for('organizations.organization_dashboard', user_id=userid))
    if org.verification_status == "blacklist":
        flash("Your organization is blacklisted. You cannot add a drive.", "error")
        return redirect(url_for('organizations.organization_dashboard', user_id=userid))

    if request.method == "POST":
        org_id = org.org_id
        title = request.form.get('title')
        description = request.form.get('description')
        min_cgpa = request.form.get('min_cgpa')
        allowed_branches = request.form.get('allowed_branches')
        passing_year = request.form.get('passing_year')
        vacancy = request.form.get('vacancy')
        drive_deadline_str = request.form.get('drive_deadline')
        drive_deadline = datetime.strptime(drive_deadline_str, "%Y-%m-%d") if drive_deadline_str else None
        drive_status = request.form.get('drive_status')

        new_drive = Recruitment(
            org_id=org_id,
            title=title,
            description=description,
            min_cgpa=min_cgpa,
            allowed_branches=allowed_branches,
            passing_years=passing_year,
            vacancy=vacancy,
            drive_deadline=drive_deadline,
            drive_status=drive_status,
        )
        db.session.add(new_drive)
        db.session.commit()
        flash("Drive added successfully.", "success")
        return redirect(url_for('organizations.organization_dashboard', user_id=userid))

    return render_template('organization/add-new-drive.html', user=Users.query.get(userid))

@drive_bp.route('/<drive_id>/view-or-edit',methods=['GET','POST'])
def view_or_edit(drive_id):
    user_type= session.get('user_type')
    drive=Recruitment.query.filter_by(drive_id=drive_id).first()
    if request.method == 'POST':
        if user_type == 'organization' or user_type == 'super-admin':
            drive.title = request.form.get('title')
            drive.description = request.form.get('description')
            drive.min_cgpa = request.form.get('min_cgpa')
            drive.allowed_branches = request.form.get('allowed_branches')
            drive.passing_years = request.form.get('passing_year')
            drive.vacancy = request.form.get('vacancy')
            drive_deadline_str = request.form.get('drive_deadline')
            drive.drive_deadline = datetime.strptime(drive_deadline_str, "%Y-%m-%d") if drive_deadline_str else None
            drive.drive_status = request.form.get('drive_status')
            if inspect(drive).modified:
                db.session.commit()
                flash('Drive updated successfully', 'success')
                return redirect(url_for('organizations.organization_dashboard', user_id=session.get('user_id')))
            else:
                flash('No changes made to the drive', 'error')
        else:
            return 'Unauthorized', 403
    return render_template('organization/view-or-edit-drive.html', drive=drive, user_type=user_type,)




