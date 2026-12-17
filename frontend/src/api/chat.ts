/** Functions for the chat endpoints. One function per backend endpoint. */

import type {
  ConversationCreated,
  ConversationSession,
  Message,
  MessageExchange,
  MessageList,
} from '../types/chat'
import { apiRequest } from './client'

export function startConversation(): Promise<ConversationCreated> {
  return apiRequest<ConversationCreated>('/conversations', { method: 'POST' })
}

export async function listMessages(session: ConversationSession): Promise<Message[]> {
  const data = await apiRequest<MessageList>(`/conversations/${session.id}/messages`, {
    token: session.token,
  })
  return data.messages
}

export function sendMessage(
  session: ConversationSession,
  content: string,
): Promise<MessageExchange> {
  return apiRequest<MessageExchange>(`/conversations/${session.id}/messages`, {
    method: 'POST',
    body: { content },
    token: session.token,
  })
}
