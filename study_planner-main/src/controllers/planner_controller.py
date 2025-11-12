from flask import Blueprint, request, jsonify
from src.services.planner_agent import PlannerAgent

planner_bp = Blueprint('planner', __name__)
agent = PlannerAgent()

@planner_bp.route('/plan', methods=['POST'])
def build_plan():
    body = request.json or {}
    topics = body.get('topics', [])
    days = int(body.get('days', 7))
    if not topics:
        return jsonify({"error": "topics required"}), 400
    plan = agent.build_plan(topics, days=days)
    return jsonify({"plan": plan})
