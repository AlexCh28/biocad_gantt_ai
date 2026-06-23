import { ChatPanel } from "./components/ChatPanel/ChatPanel";
import { GanttView } from "./components/GanttView/GanttView";
import "./styles/app.css";

function App() {
  return (
    <div className="app-layout">
      <main className="gantt-area">
        <GanttView />
      </main>
      <aside className="chat-area">
        <ChatPanel />
      </aside>
    </div>
  );
}

export default App;
