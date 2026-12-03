# frozen_string_literal: true

module Pinecall
  # What the bridge hands a call's hooks of its conversation: the state it carries on, and a model's reading of it.
  module Bridge
    module_function

    # The agent's state as the contact's last conversation with it ended, which a written call carries on:
    # none for a spoken call, which carries nothing on, and none, said, when the gateway could not answer.
    def carried_of(client, call)
      return nil unless call.medium == "text"

      state = client.carried_state(call.id)
      state.empty? ? nil : state
    rescue StandardError => e
      warn("pinecall: #{call.id}: opens without the state of the conversation it carries on: #{e.message}")
      nil
    end

    # Open the agent on the state its last conversation left. A class that changed since may not take it (a stage
    # it no longer has): the call opens on its own state, and the process says so.
    def open_on(instance, carried, call)
      own = instance.snapshot
      instance.start_in(carried)
    rescue StandardError => e
      instance.restore(own)
      warn("pinecall: #{call.id}: opens without the state of the conversation it carries on: #{e.message}")
    end

    # Run `on_end` with the conversation to read. What it wrote is the state the contact's next conversation
    # carries on, so it is sent before `call.done`; the wire names no cause for it.
    def ended(serving, call, client)
      hooked(serving, call, :on_end, Conversation.new(serving.world) { |asked| client.extract_conversation(call.id, asked) })
      wrote = serving.agent.changes.select { |change| change.author == "hook:on_end" }.map(&:field).uniq
      call.set_state(state_of(serving), wrote) unless wrote.empty?
    end
  end
end
