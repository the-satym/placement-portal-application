from flask import Blueprint, render_template, request, redirect, url_for, session
from datetime import datetime, timedelta

from sqlalchemy.testing.suite.test_reflection import users

from models import Recruitment, db, Users, Organizations, Applications, Students, Resumes, Notifications, Blogs
from sqlalchemy import or_

from routes import organizations_bp

others_bp = Blueprint('others', __name__)


@others_bp.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        auth_type = request.form.get('auth-type')
        feature_type = request.form.get('explore-drives')
        if auth_type == 'admin-login':
            return redirect(url_for('auth.admin_login'))
        elif auth_type == 'student-signup':
            return redirect(url_for('auth.student_signup'))
        elif auth_type == 'student-login':
            return redirect(url_for('auth.student_login'))
        elif auth_type == 'org-signup':
            return redirect(url_for('auth.organization_signup'))
        elif auth_type == 'org-login':
            return redirect(url_for('auth.organization_login'))
        elif feature_type == 'explore-drives':
            return redirect(url_for('others.explore_drives'))
    return render_template('includes/index.html',user=Users.query.get(session.get('user_id')))


@others_bp.route('/explore_drives', methods=['GET'])
def explore_drives():
    today = datetime.now() - timedelta(days=30)
    user = Users.query.get(session.get('user_id')) if session.get('user_id') else None
    org = user.organizations if user and user.user_type == "organization" else None
    org_drives = Recruitment.query.filter_by(org_id=org.org_id).all() if org else []

    search_query = request.args.get('query', '').strip()

    if search_query:
        drives = Recruitment.query.filter(
            db.and_(
                db.or_(Recruitment.drive_status == "open", Recruitment.created_at >= today),
                db.or_(
                    Recruitment.title.ilike(f'%{search_query}%'),
                    Recruitment.organization.has(Organizations.name.ilike(f'%{search_query}%'))
                )
            )
        ).all()
    else:
        drives = Recruitment.query.filter(
            db.or_(Recruitment.drive_status == "open", Recruitment.created_at >= today)
        ).all()

    return render_template(
        'includes/explore-drive.html',
        drives=drives,
        org_drives=org_drives,
        user=user,
        search_query=search_query
    )

@others_bp.route('/about')
def about():
    return render_template('includes/about.html', user=Users.query.get(session.get('user_id')))


@others_bp.route('/contact')
def contact():
    return render_template('includes/contact.html',user=Users.query.get(session.get('user_id')))


@others_bp.route('/privacy')
def privacy():
    return render_template('includes/privacy.html',user=Users.query.get(session.get('user_id')))


@others_bp.route('/terms')
def terms():
    return render_template('includes/terms.html', user=Users.query.get(session.get('user_id')))


@others_bp.route('/blogs')
def blogs():
    blogs = Blogs.query.order_by(Blogs.created_at.desc()).all()
    return render_template('includes/blogs.html', blogs = blogs, user=Users.query.get(session.get('user_id')))

@others_bp.route('/blog/<int:blog_id>')
def blog_page(blog_id):
    blog = Blogs.query.get_or_404(blog_id)
    return render_template('includes/blog-page.html', blog=blog, user=Users.query.get(session.get('user_id')))


@others_bp.route('/faqs')
def faqs():
    return render_template('includes/faqs.html', user=Users.query.get(session.get('user_id')))


