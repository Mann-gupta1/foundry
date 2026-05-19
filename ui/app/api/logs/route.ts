export async function GET() {
  const encoder = new TextEncoder();
  const stream = new ReadableStream({
    start(controller) {
      const msgs = [
        "foundry[serve] listening on :8000",
        "foundry[router] traffic split 90/10",
        "foundry[train] checkpoint saved step=50",
      ];
      let i = 0;
      const id = setInterval(() => {
        if (i < msgs.length) {
          controller.enqueue(encoder.encode(`data: ${msgs[i++]}\n\n`));
        } else {
          clearInterval(id);
          controller.close();
        }
      }, 500);
    },
  });

  return new Response(stream, {
    headers: {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
      Connection: "keep-alive",
    },
  });
}
