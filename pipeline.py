from agents import build_search_agent, build_reader_agent, chain, chain2


def run_research_pipeline(topic: str, on_step=None) -> dict:
    """Run the full research pipeline.

    on_step: optional callback(step_name: str, status: str, output: str | None)
             used by the UI to show progress. status is "running" or "done".
    """

    def notify(step, status, output=None):
        if on_step:
            on_step(step, status, output)

    state = {}

    # search agent
    print("search agent is running...")
    notify("search", "running")
    search_agent = build_search_agent()
    search_results = search_agent.invoke({
        "messages": [("user", f"search for recent and reliable information on the topic: {topic}")]
    })
    state["search_results"] = search_results["messages"][-1].content
    print("search agent completed. Results stored in state.")
    notify("search", "done", state["search_results"])

    # reader agent
    print("reader agent is running...")
    notify("reader", "running")
    reader_agent = build_reader_agent()
    reader_results = reader_agent.invoke({
        "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}"
        )]
    })
    state["scraped_results"] = reader_results["messages"][-1].content
    print("reader agent completed. Results stored in state.")
    notify("reader", "done", state["scraped_results"])

    # writer chain
    print("first chain is running...")
    notify("writer", "running")
    # NOTE: parentheses fix the original bug where the scraped results
    # line was a separate statement and never made it into the prompt.
    combined_results = (
        f"Search Results: {state['search_results']}\n\n"
        f"Scraped Results: {state['scraped_results']}"
    )
    state["report"] = chain.invoke({
        "topic": topic,
        "research": combined_results,
    })
    notify("writer", "done", str(state["report"]))

    # rating chain
    print("rating chain is running...")
    notify("critic", "running")
    state["rating"] = chain2.invoke({"report": state["report"]})
    notify("critic", "done", str(state["rating"]))

    return state


if __name__ == "__main__":
    topic = input("Enter a research topic: ")
    result = run_research_pipeline(topic)
    print("\nfinal report\n", result["report"])
    print("\nfinal rating\n", result["rating"])
