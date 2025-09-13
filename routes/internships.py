import logging
from flask import Blueprint, jsonify, request
from sqlalchemy import or_, func
from models import Internship, db

logger = logging.getLogger(__name__)
internships_bp = Blueprint('internships', __name__)

@internships_bp.route('/api/internships')
def get_internships():
    try:
        location = request.args.get('location', '').strip()
        category = request.args.get('category', '').strip()
        
        logger.debug(f"Searching internships - Location: '{location}', Category: '{category}'")
        
        # Get all available locations for debugging
        all_locations = db.session.query(Internship.location.distinct()).all()
        logger.debug(f"Available locations: {[loc[0] for loc in all_locations]}")
        
        query = Internship.query.filter_by(is_active=True)
        
        if location:
            standardized_location = location.strip().title()
            logger.debug(f"Searching for location: {standardized_location}")
            query = query.filter(func.lower(Internship.location) == func.lower(standardized_location))
        
        if category:
            query = query.filter(Internship.category == category)
        
        internships = query.all()
        logger.info(f"Found {len(internships)} matching internships")
        return jsonify([{
            'id': i.id,
            'title': i.title,
            'company': i.company,
            'location': i.location,
            'category': i.category,
            'stipend': i.stipend,
            'duration_months': i.duration_months
        } for i in internships])
    except Exception as e:
        logger.error(f"Error fetching internships: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e),
            "status": 500
        }), 500

@internships_bp.route('/api/recommendations')
def get_recommendations():
    location = request.args.get('location', '').strip()
    category = request.args.get('category', '').strip()
    
    logger.debug(f"Getting recommendations for Location: {location}, Category: {category}")
    
    query = Internship.query.filter_by(is_active=True, recommended=True)
    
    if location:
        query = query.filter(
            or_(
                Internship.location.ilike(f"%{location}%"),
                Internship.location == 'Remote - Any Location',
                Internship.location == 'Multiple Locations'
            )
        )
    
    if category:
        query = query.filter(Internship.category == category)
    
    # Limit to top 10 recommendations by stipend
    recommendations = query.order_by(Internship.stipend.desc()).limit(10).all()
    
    logger.info(f"Found {len(recommendations)} recommendations")
    
    return jsonify([{
        'id': r.id,
        'title': r.title,
        'company': r.company,
        'location': r.location,
        'category': r.category,
        'stipend': r.stipend,
        'duration_months': r.duration_months,
        'recommended': True
    } for r in recommendations])

@internships_bp.errorhandler(404)
def not_found_error(error):
    return jsonify({
        "error": "Not found",
        "message": "The requested resource was not found",
        "status": 404
    }), 404
