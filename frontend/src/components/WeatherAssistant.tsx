import { MessageCircleIcon, SendIcon } from "lucide-react";
import { useState } from "react";

type Message = {
  role: string;
  text: string;
};

const WeatherAssistant = () => {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");

  const send = async () => {
    setMessages([...messages, { role: "user", text: input }]);
    setInput("");
    const res = await fetch("http://localhost:8000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: input }),
    });
    const data = await res.json();
    setMessages([
      ...messages,
      { role: "user", text: input },
      { role: "assistant", text: data.reply },
    ]);
  };

  if (!open) {
    return (
      <div
        className="fixed bottom-6 right-6 bg-blue-600 text-white rounded-full p-4 shadow-lg cursor-pointer"
        onClick={() => setOpen(true)}
      >
        <MessageCircleIcon className="w-6 h-6" />
      </div>
    );
  }

  return (
    <div className="fixed bottom-6 right-6 w-96 bg-white rounded-xl shadow-lg overflow-hidden">
      <div
        className="bg-gradient-to-r from-blue-500 to-blue-600 px-4 py-3 text-white font-bold cursor-pointer"
        onClick={() => setOpen(false)}
      >
        Weather assistant
      </div>
      <div className="h-80 overflow-y-auto p-4 space-y-2">
        {messages.map((m) => (
          <div
            className={
              m.role === "user"
                ? "bg-blue-50 p-2 rounded-lg ml-8"
                : "bg-gray-50 p-2 rounded-lg mr-8"
            }
          >
            {m.text}
          </div>
        ))}
      </div>
      <div className="flex gap-2 p-3 border-t border-gray-200">
        <input
          className="flex-1 border border-gray-200 rounded-lg px-3 py-2 text-sm"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder="Ask about the weather..."
        />
        <div
          className="bg-blue-600 text-white rounded-lg p-2 cursor-pointer"
          onClick={send}
        >
          <SendIcon className="w-5 h-5" />
        </div>
      </div>
    </div>
  );
};

export default WeatherAssistant;
