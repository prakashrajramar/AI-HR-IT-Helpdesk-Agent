from rag.rag_chain import generate_rag_answer


questions = [
    "How many casual leave days are allowed?",
    "How can I reset my password?",
    "What is the work from home policy?",
    "What are the office working hours?",
    "How can I access VPN?",
    "Does the company provide free lunch?"
]


for question in questions:

    print("\n" + "=" * 60)

    print("Question:", question)

    result = generate_rag_answer(question)

    print("\nAI Answer:", result["answer"])

    print("\nSources:")

    if result["sources"]:

        for source in result["sources"]:
            print("-", source)

    else:
        print("No sources available")