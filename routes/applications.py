from flask import Blueprint, render_template, session, request, redirect, url_for,flash
from models import Students,db,Applications,Users,Recruitment

application_bp = Blueprint('applications', __name__, url_prefix='/applications')

@application_bp.route('/drive/<int:drive_id>/apply', methods=['GET', 'POST'])
def apply_to_drive(drive_id):
    user_id = session.get('user_id')
    user_type = session.get('user_type')

    if not user_id or not user_type:
        return redirect(url_for('auth.student_login'))

    if user_type != 'student':
        flash("Only students can apply to drives.", "error")
        return redirect(url_for('others.explore_drives'))

    drive = Recruitment.query.filter_by(drive_id=drive_id).first()
    if not drive:
        flash("Drive not found.", "error")
        return redirect(url_for('others.explore_drives'))

    std = Students.query.filter_by(user_id=user_id).first()

    # Profile completion check — update fields to match your model
    if not all([ std.cgpa, std.skills, std.enrolled_course, std.qualifying_year, std.gender]):
        flash("Please complete your profile before applying to drives.", "warning")
        return redirect(url_for('students.view_or_edit', std_id=std.std_id))

    if request.method == 'POST':
        if std.student_status == "placed":
            flash('You are already placed and cannot apply to new drives.', 'error')
            return redirect(url_for('others.explore_drives'))
        if std.student_status == "blacklist":
            flash('You are blacklisted and cannot apply to drives.', 'error')
            return redirect(url_for('others.explore_drives'))

        existing_application = db.session.query(
            db.exists().where(
                db.and_(
                    Applications.drive_id == drive.drive_id,
                    Applications.std_id == std.std_id
                )
            )
        ).scalar()

        if existing_application:
            flash('You have already applied to this drive.', 'error')
            return redirect(url_for('others.explore_drives'))  # was missing this!

        new_application = Applications(
            drive_id=drive.drive_id,
            std_id=std.std_id,
            resume_link=request.form.get('resume_link'),
        )
        db.session.add(new_application)
        db.session.commit()
        flash('Application submitted successfully!', 'success')
        return redirect(url_for('others.explore_drives'))

    return render_template(
        'students/apply-drive.html',
        drive=drive,
        std_info=std,
        user=Users.query.get(user_id)
    )