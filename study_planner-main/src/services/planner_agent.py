from datetime import datetime, timedelta

class PlannerAgent:
    def build_plan(self, topics, days=7):
        """
        Very simple planner. Returns a list of {"topic":..., "review_date":...}
        You should replace with spaced repetition logic later.
        """
        plan = []
        start = datetime.utcnow()
        for i, topic in enumerate(topics):
            review_date = (start + timedelta(days=i+1)).strftime("%Y-%m-%d")
            plan.append({"topic": topic, "review_date": review_date})
        return plan
