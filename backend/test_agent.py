import asyncio

from agents.agent import run_agent


async def main():

    questions = [
        "How many casual leaves are allowed?",
        "How many leave days does E102 have left?",
        "How can I reset my password?",
        "What is my leave balance?",
        "What is the work from home policy?",
        "What is the leave balance of E103?",
        "Does the company provide free lunch?"
    ]

    for question in questions:

        print("\n" + "=" * 60)

        print("Question:", question)

        try:

            result = await run_agent(question)

            print("Selected Route:", result["route"])

            print("Answer:", result["answer"])

            print("Sources:", result["sources"])

        except Exception as error:

            print("Error:", error)


if __name__ == "__main__":
    asyncio.run(main())