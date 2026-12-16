import { MessageCircleIcon, SendIcon, XIcon } from "lucide-react";
import { useState, type FormEvent } from "react";
import { sendChat, type ChatMessage } from "../api";

const MAX_MESSAGES = 20; // The backend accepts at most 20 messages per request.

const WeatherAssistant = () => {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const send = async (event: FormEvent) => {
    event.preventDefault();
    const content = input.trim();
    if (!content || pending) return;

    const conversation: ChatMessage[] = [...messages, { role: "user", content }];
    setMessages(conversation);
    setInput("");
    setError(null);
    setPending(true);
    try {
      const { reply } = await sendChat(conversation.slice(-MAX_MESSAGES));
      setMessages((current) => [...current, { role: "assistant", content: reply }]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "The assistant is unavailable");
    } finally {
      setPending(false);
    }
  };

  if (!open) {
    return (
      <button
        type="button"
        aria-label="Open weather assistant"
        className="fixed bottom-6 right-6 bg-blue-600 text-white rounded-full p-4 shadow-lg hover:bg-blue-700"
        onClick={() => setOpen(true)}
      >
        <MessageCircleIcon className="w-6 h-6" aria-hidden="true" />
      </button>
    );
  }

  return (
    <section
      aria-label="Weather assistant"
      className="fixed bottom-6 right-6 w-96 bg-white rounded-xl shadow-lg overflow-hidden"
    >
      <header className="bg-gradient-to-r from-blue-500 to-blue-600 px-4 py-3 text-white font-bold flex justify-between items-center">
        <h2>Weather assistant</h2>
        <button type="button" aria-label="Close weather assistant" onClick={() => setOpen(false)}>
          <XIcon className="w-5 h-5" aria-hidden="true" />
        </button>
      </header>
      <ol className="h-80 overflow-y-auto p-4 space-y-2" aria-live="polite">
        {messages.map((message, index) => (
          <li
            key={index}
            className={
              message.role === "user" ? "bg-blue-50 p-2 rounded-lg ml-8" : "bg-gray-50 p-2 rounded-lg mr-8"
            }
          >
            {message.content}
          </li>
        ))}
        {pending && <li className="text-gray-500 text-sm">Thinking…</li>}
        {error && (
          <li role="alert" className="text-red-700 text-sm">
            {error}
          </li>
        )}
      </ol>
      <form className="flex gap-2 p-3 border-t border-gray-200" onSubmit={send}>
        <input
          className="flex-1 border border-gray-200 rounded-lg px-3 py-2 text-sm"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about the weather..."
          aria-label="Message"
          maxLength={2000}
        />
        <button
          type="submit"
          aria-label="Send message"
          disabled={pending || !input.trim()}
          className="bg-blue-600 text-white rounded-lg p-2 disabled:opacity-50"
        >
          <SendIcon className="w-5 h-5" aria-hidden="true" />
        </button>
      </form>
    </section>
  );
};

export default WeatherAssistant;
