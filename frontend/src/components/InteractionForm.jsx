import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { submitInteraction } from '../store/crmSlice';

const today = () => new Date().toISOString().slice(0, 10);
const initial = () => ({ hcp_id:'', channel:'In-person', interaction_date:today(), interaction_time:'', attendees:'', topics:'', materials:'', samples:'', sentiment:'Neutral', follow_up_actions:'', voice_consent:false, discussion:'', outcome:'Follow-up required', products:'CardioZen' });

export default function InteractionForm({ openChat }) {
  const dispatch = useDispatch();
  const hcps = useSelector((state) => state.crm.hcps);
  const [saved, setSaved] = useState(false);
  const [form, setForm] = useState(initial);
  const change = (event) => setForm({ ...form, [event.target.name]: event.target.type === 'checkbox' ? event.target.checked : event.target.value });
  const submit = async (event) => {
    event.preventDefault();
    const response = await dispatch(submitInteraction({ ...form, hcp_id: Number(form.hcp_id) }));
    if (!response.error) { setSaved(true); setForm(initial()); setTimeout(() => setSaved(false), 2500); }
  };
  return <section className="panel"><div className="panel-title"><div><span className="eyebrow">Structured logging</span><h2>Log HCP interaction</h2></div><span className="secure">Compliance-ready</span></div>
    <div className="interaction-workspace"><form onSubmit={submit}>
      <h3 className="section-heading">Interaction details</h3>
      <div className="grid"><label>HCP name<select required name="hcp_id" value={form.hcp_id} onChange={change}><option value="">Search or select HCP...</option>{hcps.map((hcp) => <option key={hcp.id} value={hcp.id}>{hcp.name} - {hcp.specialty}</option>)}</select></label><label>Interaction type<select name="channel" value={form.channel} onChange={change}><option>In-person</option><option>Video call</option><option>Phone</option><option>Email</option></select></label><label>Date<input type="date" name="interaction_date" value={form.interaction_date} onChange={change}/></label><label>Time<input type="time" name="interaction_time" value={form.interaction_time} onChange={change}/></label></div>
      <label>Attendees<input name="attendees" value={form.attendees} onChange={change} placeholder="Enter names or search..."/></label><label>Topics discussed<textarea name="topics" value={form.topics} onChange={change} placeholder="Enter key discussion points..."/></label><label className="consent"><input type="checkbox" name="voice_consent" checked={form.voice_consent} onChange={change}/> I have consent to summarize from a voice note</label>
      <h3 className="section-heading">Materials and samples distributed</h3><div className="grid"><label>Materials shared<input name="materials" value={form.materials} onChange={change} placeholder="e.g. CardioZen dosing guide"/></label><label>Samples distributed<input name="samples" value={form.samples} onChange={change} placeholder="e.g. 2 sample packs"/></label></div>
      <label>Observed HCP sentiment<div className="sentiments">{['Positive','Neutral','Negative'].map((item) => <label key={item}><input type="radio" name="sentiment" value={item} checked={form.sentiment === item} onChange={change}/>{item}</label>)}</div></label>
      <div className="grid"><label>Products discussed<input name="products" value={form.products} onChange={change}/></label><label>Outcome<select name="outcome" value={form.outcome} onChange={change}><option>Follow-up required</option><option>Positive engagement</option><option>Information shared</option><option>No action needed</option></select></label></div>
      <label>Discussion notes<textarea required name="discussion" value={form.discussion} onChange={change} placeholder="Capture clinical questions, objections, next steps, and HCP feedback..."/></label><label>Follow-up actions<textarea name="follow_up_actions" value={form.follow_up_actions} onChange={change} placeholder="Enter next steps or tasks..."/></label><div className="form-footer"><small>AI will create a short summary and extract key entities.</small><button>{saved ? 'Saved' : 'Save interaction'}</button></div>
    </form><aside className="copilot"><span className="eyebrow">AI assistant</span><h3>Interaction copilot</h3><p>Log details here or use conversational chat for hands-free help.</p><div className="copilot-box">Try: "Dr. Aisha Sharma discussed CardioZen, requested a dosing guide, and needs a follow-up next week."</div><h4>AI suggested follow-ups</h4><ul><li>Schedule a follow-up meeting in 2 weeks</li><li>Share the approved dosing guide</li><li>Record HCP feedback in the profile</li></ul><button type="button" className="secondary" onClick={openChat}>Open AI chat</button></aside></div>
  </section>;
}
