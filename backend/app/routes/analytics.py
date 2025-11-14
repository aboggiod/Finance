"""Analytics Routes"""
from flask import Blueprint, request, jsonify
from ..utils.decorators import jwt_required_with_user
from ..services.analytics_service import AnalyticsService

bp = Blueprint('analytics', __name__)

@bp.route('/summary', methods=['GET'])
@jwt_required_with_user
def get_summary(current_user):
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)
    summary = AnalyticsService.get_monthly_summary(current_user.id, year, month)
    return jsonify(summary), 200

@bp.route('/trends', methods=['GET'])
@jwt_required_with_user
def get_trends(current_user):
    months = request.args.get('months', 6, type=int)
    trends = AnalyticsService.get_spending_trends(current_user.id, months)
    return jsonify({'trends': trends}), 200

@bp.route('/credit-overview', methods=['GET'])
@jwt_required_with_user
def get_credit_overview(current_user):
    overview = AnalyticsService.get_credit_overview(current_user.id)
    return jsonify(overview), 200
