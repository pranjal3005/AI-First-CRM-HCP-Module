import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { loadData } from './store/crmSlice';
import InteractionForm from './components/InteractionForm';
import AgentChat from './components/AgentChat';
import RecentInteractions from './components/RecentInteractions';

export default function App() {
  const dispatch = useDispatch();
  const loadError = useSelector((state) => state.crm.loadError);
  const [mode, setMode] = useState('form');
  useEffect(() => { dispatch(loadData()); }, [dispatch]);
  return <main>
    <header><div className="brand"><div className="mark">+</div><span>HCP <b>Connect</b> AI</span></div><div className="rep">Pranjal Patil <span>Field Representative</span></div></header>
    <section className="hero"><div><span className="eyebrow">Customer relationship management</span><h1>Every HCP conversation,<br/><i>made more meaningful.</i></h1><p>Capture valuable field insights through the method that feels natural to you.</p></div><div className="hero-card"><strong>Today's focus</strong><p>Log compliant, actionable interactions and let AI keep the next step clear.</p></div></section>
    {loadError && <p className="api-error">{loadError}</p>}
    <nav><button className={mode === 'form' ? 'active' : ''} onClick={() => setMode('form')}>Structured form</button><button className={mode === 'chat' ? 'active' : ''} onClick={() => setMode('chat')}>Conversational AI</button></nav>
    {mode === 'form' ? <InteractionForm openChat={() => setMode('chat')} /> : <AgentChat />}
    <RecentInteractions />
    <footer>HCP Connect AI | Demonstration environment | Use approved content only</footer>
  </main>;
}
