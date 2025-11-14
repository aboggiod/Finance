"""Frontend Routes - Serve HTML pages"""
from flask import Blueprint, render_template, redirect, url_for

bp = Blueprint('frontend', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@bp.route('/login')
def login():
    return render_template('login.html')

@bp.route('/register')
def register():
    return render_template('register.html')

@bp.route('/bills')
def bills():
    return render_template('bills.html')

@bp.route('/credit')
def credit():
    return render_template('credit.html')
