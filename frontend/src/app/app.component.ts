import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface Message {
  role: 'user' | 'agent';
  text: string;
  time: Date;
}

interface Incident {
  ticket_id: number;
  customer_name: string;
  customer_email: string;
  product: string;
  category: string;
  issue_description: string;
  priority: string;
  status: string;
  ticket_created_date: string;
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent implements OnInit {
  title = 'Customer Service Agent Workspace';
  
  messages: Message[] = [];
  newMessageText = '';
  loading = false;
  
  sessionId = '';
  userId = 'user-' + Math.random().toString(36).substring(2, 9);
  
  backendUrl = 'http://127.0.0.1:8081';
  
  statsTitle = 'Dashboard Statistics';
  statsData: Incident[] = [];
  statsLoading = false;
  currentStatType: 'none' | 'critical' | 'open' = 'none';

  constructor(private http: HttpClient) {}

  ngOnInit() {
    this.addSystemMessage("Hello! I am your Customer Service Troubleshooting Assistant. How can I help you today? You can report an incident, ask me to create a support ticket, or ask me to close a ticket.");
    this.initializeSession();
  }

  initializeSession() {
    this.http.post<any>(`${this.backendUrl}/apps/app/users/${this.userId}/sessions`, {}).subscribe({
      next: (res) => {
        this.sessionId = res.id;
        console.log("Session initialized:", this.sessionId);
      },
      error: (err) => {
        console.error("Failed to initialize session. Using temporary local fallback.", err);
        this.sessionId = 'fallback-session-' + Date.now();
      }
    });
  }

  sendMessage() {
    const text = this.newMessageText.trim();
    if (!text || this.loading) return;

    this.newMessageText = '';
    
    // Add user message to UI
    this.messages.push({
      role: 'user',
      text: text,
      time: new Date()
    });

    this.loading = true;

    // Send payload to ADK backend runner
    const payload = {
      app_name: 'app',
      user_id: this.userId,
      session_id: this.sessionId,
      new_message: {
        role: 'user',
        parts: [{ text: text }]
      }
    };

    this.http.post<any[]>(`${this.backendUrl}/run`, payload).subscribe({
      next: (events) => {
        this.loading = false;
        
        let agentReply = '';
        
        // Parse agent events
        for (const event of events) {
          if (event.author !== 'user' && event.content && event.content.parts) {
            const partsText = event.content.parts
              .map((p: any) => p.text)
              .filter(Boolean)
              .join('');
            agentReply += partsText;
          }
        }

        if (!agentReply) {
          agentReply = "I received your message, but didn't generate a text response. Please let me know how I can assist with troubleshooting or tickets.";
        }

        this.messages.push({
          role: 'agent',
          text: agentReply,
          time: new Date()
        });

        // Auto-refresh stats if the user closed/created a ticket
        if (this.currentStatType !== 'none') {
          setTimeout(() => {
            if (this.currentStatType === 'critical') this.showCriticalIncidents();
            if (this.currentStatType === 'open') this.showOpenIncidents();
          }, 1500);
        }
      },
      error: (err) => {
        this.loading = false;
        console.error("Error communicating with agent runner:", err);
        let errorMsg = "Sorry, I am having trouble connecting to the backend service. Please check if the backend server is running on port 8081.";
        if (err.status !== 0) {
          errorMsg = `The backend service returned an error (status ${err.status}). If this is a quota/rate-limit error, please verify that your Gemini API key is associated with a Google AI Studio project that has "Pay-as-you-go" billing explicitly enabled, as Google otherwise defaults requests to the Free Tier limit.`;
        }
        this.messages.push({
          role: 'agent',
          text: errorMsg,
          time: new Date()
        });
      }
    });
  }

  addSystemMessage(text: string) {
    this.messages.push({
      role: 'agent',
      text: text,
      time: new Date()
    });
  }

  showCriticalIncidents() {
    this.statsLoading = true;
    this.currentStatType = 'critical';
    this.statsTitle = 'Top 10 Critical Incidents';
    this.http.get<Incident[]>(`${this.backendUrl}/api/tickets/critical`).subscribe({
      next: (data) => {
        this.statsData = data;
        this.statsLoading = false;
      },
      error: (err) => {
        console.error("Error loading critical incidents:", err);
        this.statsLoading = false;
      }
    });
  }

  showOpenIncidents() {
    this.statsLoading = true;
    this.currentStatType = 'open';
    this.statsTitle = 'Recent Open Incidents';
    this.http.get<Incident[]>(`${this.backendUrl}/api/tickets/open`).subscribe({
      next: (data) => {
        this.statsData = data;
        this.statsLoading = false;
      },
      error: (err) => {
        console.error("Error loading open incidents:", err);
        this.statsLoading = false;
      }
    });
  }
}
