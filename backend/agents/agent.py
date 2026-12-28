import re
import asyncio

from pocketflow import AsyncNode, AsyncFlow

from rag.rag_chain import generate_rag_answer
from mcp_server.client import fetch_leave_balance


# Question Router
class RouterNode(AsyncNode):

    async def prep_async(self, shared):
        return shared["question"].lower()

    async def exec_async(self, question):

        balance_keywords = [
            "leave balance",
            "remaining leave",
            "leaves left",
            "available leaves",
            "leave days left",
            "leaves remaining"
        ]

        if any(word in question for word in balance_keywords):
            return "mcp"

        if "leave" in question and re.search(
            r"\b(left|remaining|balance)\b",
            question
        ):
            return "mcp"

        return "rag"

    async def post_async(self, shared, prep_res, exec_res):
        return exec_res


# RAG Agent Node
class RAGNode(AsyncNode):

    async def prep_async(self, shared):
        return shared["question"]

    async def exec_async(self, question):

        return await asyncio.to_thread(
            generate_rag_answer,
            question
        )

    async def post_async(self, shared, prep_res, exec_res):

        shared["answer"] = exec_res["answer"]
        shared["sources"] = exec_res["sources"]
        shared["route"] = "RAG"


# MCP Agent Node
class MCPNode(AsyncNode):

    async def prep_async(self, shared):
        return shared["question"]

    async def exec_async(self, question):

        employee_ids = re.findall(
            r"\bE\d+\b",
            question.upper()
        )

        # Demo employee access restriction
        if any(emp != "E102" for emp in employee_ids):

            return {
                "answer": "Access denied for this employee.",
                "sources": []
            }

        employee_id = "E102"

        result = await fetch_leave_balance(employee_id)

        if "error" in result:

            return {
                "answer": result["error"],
                "sources": []
            }

        if (
            result.get("employee_id") != employee_id
            or type(result.get("remaining_leaves")) is not int
        ):
            return {
                "answer": "Unable to verify leave balance.",
                "sources": []
            }

        remaining = result["remaining_leaves"]

        return {
            "answer": (
                f"Employee {employee_id} has "
                f"{remaining} leave days remaining."
            ),
            "sources": [
                "PostgreSQL - Leave Balance via MCP"
            ]
        }

    async def post_async(self, shared, prep_res, exec_res):

        shared["answer"] = exec_res["answer"]
        shared["sources"] = exec_res["sources"]
        shared["route"] = "MCP"


# Build Agent Workflow
def create_agent():

    router = RouterNode()
    rag = RAGNode()
    mcp = MCPNode()

    router - "rag" >> rag
    router - "mcp" >> mcp

    return AsyncFlow(start=router)


# Execute Agent
async def run_agent(question: str):

    shared = {
        "question": question,
        "answer": "",
        "sources": [],
        "route": ""
    }

    agent = create_agent()

    await agent.run_async(shared)

    return {
        "answer": shared["answer"],
        "sources": shared["sources"],
        "route": shared["route"]
    }