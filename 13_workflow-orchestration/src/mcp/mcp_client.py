import asyncio
# 공식 MCP Python SDK(mcp 패키지)의 Client 구성 요소
# - streamable_http_client: Transport 계층 (메시지를 "어떻게 보낼지" → Streamable HTTP)
# - ClientSession: 프로토콜 계층 (JSON-RPC 메시지를 "어떻게 주고받을지" + 세션 관리)
from mcp.client.streamable_http import streamable_http_client
from mcp.client.session import ClientSession

# mcp_server.py가 띄운 서버 주소 (서버를 먼저 실행해 둬야 함)
SERVER_URL = "http://127.0.0.1:8000/mcp"


async def main():
    # Transport 연결: 서버와 통신할 통로를 연다
    #   read_stream  = 서버 → 나 (응답을 읽는 통로)
    #   write_stream = 나 → 서버 (요청을 쓰는 통로)
    async with streamable_http_client(SERVER_URL) as (read_stream, write_stream):
        # 통로 위에 MCP 세션(대화 단위)을 만든다
        #   async with 블록을 벗어나면 세션과 연결이 자동으로 정리됨
        async with ClientSession(read_stream=read_stream, write_stream=write_stream) as session:
            # 1. 세션 초기화 (MCP Handshake)
            #   - Postman에서 손으로 했던 ① initialize + ② notifications/initialized를 대신 해줌
            #   - 서버와 프로토콜 버전·기능(capabilities: tools/resources/prompts)을 협상
            #   - 서버가 응답 헤더로 mcp-session-id 발급 → 이후 요청에 SDK가 자동으로 첨부
            #   - 이걸 안 하고 바로 요청하면 "Missing session ID" 에러
            await session.initialize() # mcp-session-id

            # 2. 도구 목록 조회
            #   - JSON-RPC method "tools/list" 요청을 보내는 것과 같음
            #   - 결과에 도구 이름(name), 설명(description), 입력 스키마(inputSchema)가 담김
            tools = await session.list_tools()
            print(tools)

            # 3. 도구 호출
            tool_res = await session.call_tool(
                "calculate_student_discount",
                arguments={"price": 60000, "discount_rate": 0.25}
            )

            print("==호출 결과==")
            print(tool_res)


if __name__ == "__main__":
    asyncio.run(main())