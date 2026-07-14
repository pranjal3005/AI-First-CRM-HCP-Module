import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const loadData = createAsyncThunk('crm/loadData', async () => {
  const [hcps, interactions] = await Promise.all([fetch(`${API}/hcps`), fetch(`${API}/interactions`)]);
  return { hcps: await hcps.json(), interactions: await interactions.json() };
});
export const submitInteraction = createAsyncThunk('crm/submitInteraction', async (data) => {
  const res = await fetch(`${API}/interactions`, { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(data) });
  if (!res.ok) throw new Error('Could not save interaction'); return res.json();
});
export const sendMessage = createAsyncThunk('crm/sendMessage', async (message) => {
  const res = await fetch(`${API}/agent/chat`, { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({message}) });
  if (!res.ok) throw new Error('The AI assistant is unavailable'); return res.json();
});
const slice = createSlice({
  name:'crm', initialState:{hcps:[], interactions:[], status:'idle', loadError:'', messages:[{role:'assistant', content:'Hi! I can log a meeting, show an HCP profile, create a follow-up, find approved materials, or edit an interaction.'}]},
  reducers:{ addUserMessage:(state, action)=>{state.messages.push({role:'user',content:action.payload})} },
  extraReducers:(b)=>b
    .addCase(loadData.fulfilled,(s,a)=>{s.hcps=a.payload.hcps;s.interactions=a.payload.interactions;s.loadError=''})
    .addCase(loadData.rejected,(s)=>{s.loadError='The backend is not connected yet. Start FastAPI on port 8000, then refresh this page.'})
    .addCase(submitInteraction.fulfilled,(s,a)=>{s.interactions.unshift(a.payload)})
    .addCase(sendMessage.pending,(s)=>{s.status='thinking'})
    .addCase(sendMessage.fulfilled,(s,a)=>{s.status='idle';s.messages.push({role:'assistant',content:a.payload.answer,tool:a.payload.tool_used}); if(a.payload.tool_used==='log_interaction') s.interactions.unshift(a.payload.data)})
    .addCase(sendMessage.rejected,(s)=>{s.status='idle';s.messages.push({role:'assistant',content:'Sorry, I could not reach the AI service.'})})
});
export const { addUserMessage } = slice.actions; export default slice.reducer;
