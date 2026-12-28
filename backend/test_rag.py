from rag.retriever import retrieve_documents


questions = [
    "How many casual leaves are allowed?",
    "How can I reset my password?",
    "What is the work from home policy?",
    "What are the office working hours?",
    "How can I access VPN?"
]


for question in questions:

    print("\n" + "=" * 60)

    print("Question:", question)

    results = retrieve_documents(
        question,
        top_k=2
    )

    if not results:
        print("No relevant policy found.")
        continue

    for result in results:

        print("\nSource:", result["source"])

        print("Section:", result["section"])

        print("Similarity Score:", result["score"])

        print("Content:", result["content"])