from planner import PlannerAgent

if __name__ == "__main__":
    planner = PlannerAgent("MacBook Air 13-inch M4", target_price=1500)# target price ->the most you're willing to pay - set this yourself
    planner.run()
    
    