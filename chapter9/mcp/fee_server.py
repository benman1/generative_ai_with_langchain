from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Fees")

FEES = {"LHR-KEF": 40, "LHR-NRT": 65}


@mcp.tool()
def change_fee(route: str) -> int:
    """Return the flight change fee in GBP for a route such as LHR-KEF."""
    if route not in FEES:
        raise ValueError(f"unknown route {route!r}")
    return FEES[route]


if __name__ == "__main__":
    mcp.run(transport="stdio")
