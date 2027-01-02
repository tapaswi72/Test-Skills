# =============================================================================
# Gift Recommender -- A LangGraph Learning Project
# =============================================================================
#
# This project teaches you how LangGraph works by building a Gift Recommender
# assistant that suggests personalized gift ideas.

## WHAT THIS DOES:
# A user describes the recipient, occasion, and budget. Three gift specialists
# run in parallel, suggesting practical, sentimental, and experience-based gifts.
# A decision node routes to either a budget-friendly or premium gift guide.
#
# LANGGRAPH CONCEPTS COVERED:
# 1. State Management (Pydantic) -- recipient, occasion, and budget flow through the graph
# 2. Nodes -- each specialist suggests a different type of gift
# 3. Parallel Execution -- practical, sentimental, and experience suggestions run in parallel
# 4. Fan-in -- wait for all three suggestions before deciding which gift guide to create
# 5. Conditional Edges -- route to the budget-friendly or premium gift guide
# 6. Graph Compilation -- turn the graph definition into a runnable app
#
# GRAPH STRUCTURE:
#
#   START
#     |
#   understand_purpose
#     |
#     +---> suggest_practical_gift --------+
#     |                               |
#     +---> suggest_sentimental_gift ------+---> choose_gift_guide
#     |                               |         |
#     +---> suggest_experience_gift ---------+    (conditional)
#                                        /          \
#                                   budget-friendly?        premium?
#                                     |               |
#                               budget_gift_guide    premium_gift_guide
#                                     |               |
#                                    END             END
#
# HOW TO RUN:
#   python gift_recommender_graph.py
#
# DEPENDENCIES (same as requirements.txt):
#   langgraph, langchain-openai, python-dotenv, pydantic
#
# =============================================================================

import sys
import operator
from typing import Annotated, Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

sys.stdout.reconfigure(encoding="utf-8")
load_dotenv()

class GiftState(BaseModel):
    user_purpose: str  # Recipient, occasion, and relevant interests
    budget: float = Field(gt=0)
    budget_currency: str

    understood_purpose: str = ""
    practical_gift: str = ""
    sentimental_gift: str = ""
    experience_gift: str = ""

    gift_tier: Literal["budget", "premium"] | None = None
    selection_reason: str = ""
    final_recommendation: str = ""

    messages: Annotated[list[str], operator.add] = Field(default_factory=list)

class GiftGuideDecision(BaseModel):
    gift_tier: Literal["budget", "premium"]
    selection_reason: str

llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0.7)

def understand_purpose(state: GiftState) -> dict:
    response = llm.invoke(
        "Summarize the gift request as a concise shopping brief. "
        "Include the recipient, occasion, and interests when provided. "
        "Do not invent missing details.\n\n"
        f"User request:\n{state.user_purpose}"
    )
    return {
        "understood_purpose": response.content,
        "messages": ["[understand_purpose] Prepared gift brief"],
    }

def suggest_practical_gift(state: GiftState) -> dict:
    response = llm.invoke(
        "You are a practical gift specialist. Recommend one useful gift "
        "for the recipient's daily life.\n"
        f"Gift brief: {state.understood_purpose}\n"
        f"Maximum budget: {state.budget} {state.budget_currency}\n"
        "Explain why it suits the recipient and give an estimated price "
        "in the specified currency. Treat the price as an estimate, not a "
        "guarantee of current pricing, and keep it within the budget."
    )
    return {
        "practical_gift": response.content,
        "messages": ["[suggest_practical_gift] Done"],
    }

def suggest_sentimental_gift(state: GiftState) -> dict:
    response = llm.invoke(
        "You are a sentimental gift specialist. Recommend one personal, "
        "emotionally meaningful gift.\n"
        f"Gift brief: {state.understood_purpose}\n"
        f"Maximum budget: {state.budget} {state.budget_currency}\n"
        "Explain why it would feel meaningful to this recipient. Give an "
        "estimated price in the specified currency and keep it within budget. "
        "Use only details in the brief; do not invent personal history."
    )
    return {
        "sentimental_gift": response.content,
        "messages": ["[suggest_sentimental_gift] Done"],
    }

def suggest_experience_gift(state: GiftState) -> dict:
    response = llm.invoke(
        "You are an experience-gift specialist. Recommend one activity or "
        "experience rather than a physical object.\n"
        f"Gift brief: {state.understood_purpose}\n"
        f"Maximum budget: {state.budget} {state.budget_currency}\n"
        "Explain why it suits the recipient and give an estimated price in "
        "the specified currency. Treat the price as an estimate, not a "
        "guarantee of current pricing, and keep it within budget. Do not "
        "invent interests or personal details."
    )
    return {
        "experience_gift": response.content,
        "messages": ["[suggest_experience_gift] Done"],
    }

def choose_gift_guide(state: GiftState) -> dict:
    if state.budget > 100:
        gift_tier = "premium"
        reason = f"Budget is above 100 {state.budget_currency}."
    else:
        gift_tier = "budget"
        reason = f"Budget is 100 {state.budget_currency} or less."

    return {
        "gift_tier": gift_tier,
        "selection_reason": reason,
        "messages": [f"[choose_gift_guide] Selected {gift_tier}"],
    }

def budget_gift_guide(state: GiftState) -> dict:
    response = llm.invoke(
        "Create a concise, budget-friendly gift guide for this recipient. "
        "Use the three specialist suggestions and prioritize affordable "
        "options. Do not invent recipient details or claim prices are "
        "guaranteed current.\n"
        f"Gift brief: {state.understood_purpose}\n"
        f"Budget: {state.budget} {state.budget_currency}\n"
        f"Reason for budget tier: {state.selection_reason}\n"
        f"Practical: {state.practical_gift}\n"
        f"Sentimental: {state.sentimental_gift}\n"
        f"Experience: {state.experience_gift}"
    )
    return {
        "final_recommendation": response.content,
        "messages": ["[budget_gift_guide] Created budget-friendly guide"],
    }

def premium_gift_guide(state: GiftState) -> dict:
    response = llm.invoke(
        "Create a concise premium gift guide for this recipient. "
        "Favor higher-end options from the specialist suggestions while "
        "respecting the user's maximum budget. Do not invent recipient "
        "details or claim prices are guaranteed current.\n"
        f"Gift brief: {state.understood_purpose}\n"
        f"Budget: {state.budget} {state.budget_currency}\n"
        f"Reason for premium tier: {state.selection_reason}\n"
        f"Practical: {state.practical_gift}\n"
        f"Sentimental: {state.sentimental_gift}\n"
        f"Experience: {state.experience_gift}"
    )
    return {
        "final_recommendation": response.content,
        "messages": ["[premium_gift_guide] Created premium guide"],
    }

def route_gift_guide(state: GiftState) -> Literal["budget", "premium"]:
    if state.gift_tier is None:
        raise ValueError("choose_gift_guide did not set gift_tier")
    return state.gift_tier


graph = StateGraph(GiftState)

graph.add_node("understand_purpose", understand_purpose)
graph.add_node("suggest_practical_gift", suggest_practical_gift)
graph.add_node("suggest_sentimental_gift", suggest_sentimental_gift)
graph.add_node("suggest_experience_gift", suggest_experience_gift)
graph.add_node("choose_gift_guide", choose_gift_guide)
graph.add_node("budget_gift_guide", budget_gift_guide)
graph.add_node("premium_gift_guide", premium_gift_guide)

graph.add_edge(START, "understand_purpose")
graph.add_edge("understand_purpose", "suggest_practical_gift")
graph.add_edge("understand_purpose", "suggest_sentimental_gift")
graph.add_edge("understand_purpose", "suggest_experience_gift")

graph.add_edge(
    ["suggest_practical_gift", "suggest_sentimental_gift", "suggest_experience_gift"],
    "choose_gift_guide",
)

graph.add_conditional_edges(
    "choose_gift_guide",
    route_gift_guide,
    {
        "budget": "budget_gift_guide",
        "premium": "premium_gift_guide",
    },
)

graph.add_edge("budget_gift_guide", END)
graph.add_edge("premium_gift_guide", END)

app = graph.compile()

def run_gift_recommendation(
    user_purpose: str,
    budget: float,
    budget_currency: str,
) -> dict:
    result = app.invoke(
        GiftState(
            user_purpose=user_purpose,
            budget=budget,
            budget_currency=budget_currency,
        )
    )

    print("\n" + "=" * 55)
    print("  YOUR GIFT GUIDE")
    print("=" * 55)
    print(f"\n{result['final_recommendation']}")

    print("\n" + "-" * 55)
    print("  MESSAGE LOG")
    print("-" * 55)
    for message in result["messages"]:
        print(f"  {message}")

    return result


if __name__ == "__main__":
    print("\nGIFT RECOMMENDER")
    print("Type 'quit' to exit.\n")

    while True:
        user_purpose = input(
            "Describe the recipient, occasion, and interests > "
        ).strip()

        if user_purpose.lower() in ("quit", "exit", "q"):
            break
        if not user_purpose:
            continue

        while True:
            try:
                budget = float(input("Maximum budget amount > ").strip())
            except ValueError:
                print("Enter a number only, for example: 100.\n")
                continue

            if budget <= 0:
                print("Budget must be greater than zero.\n")
                continue

            break

        budget_currency = input("Budget currency (for example, USD) > ").strip()
        if not budget_currency:
            print("Currency is required.\n")
            continue

        run_gift_recommendation(user_purpose, budget, budget_currency)
        print()