from mcp.server.fastmcp import FastMCP
from duckduckgo_search import DDGS

# Initialize the MCP server
mcp = FastMCP("VoiceAgentWebSearch")

@mcp.tool()
def search_web(query: str) -> str:
    """
    Search the web for an answer to a query.
    Use this tool as a fallback if the database does not contain the answer, or for general knowledge questions.
    """
    try:
        # DDGS instance for search
        ddgs = DDGS()
        print(f"Searching web for: {query}")
        results = list(ddgs.text(query, max_results=3))
            
        if not results:
            return "No useful results found on the web."
        
        # Format the output into a single string for the LLM
        formatted_results = "Web Search Results:\\n"
        for i, res in enumerate(results):
            formatted_results += f"{i+1}. Title: {res['title']}\\n   Snippet: {res['body']}\\n"
            
        return formatted_results
    except Exception as e:
        return f"Error executing web search: {str(e)}"

if __name__ == "__main__":
    # Start the MCP server when run directly
    mcp.run()
