# frozen_string_literal: true

require "test_helper"

# A written call opens where the contact's last conversation with the agent left it, and on_end reads the whole conversation.
class BridgeConversationTest < Minitest::Test
  INTEREST = {
    type: "object",
    properties: { interested: { type: "boolean" }, property: { type: "string" } },
    required: %w[interested]
  }.freeze

  # Atiende a quien escribe por una propiedad.
  class Mostrador < Pinecall::Agent
    state :passed, []
    state :interest
    view template: "Buenas."

    def on_call(_call) = log("on_call.saw", { passed: })

    def on_end(conversation)
      read = conversation.extract(INTEREST, instructions: "Interest in one property.")
      self.interest = read[:property] || "some property" if read[:interested]
    end
  end

  def setup
    @gateway = Pinecall::Testing::Gateway.new
    Pinecall.mount(Mostrador, client: @gateway)
  end

  def test_a_written_call_opens_on_the_state_its_last_conversation_left_before_on_call_reads_it
    @gateway.carries("CA_1", { passed: ["Nicolás"] })
    call = written

    assert_equal [{ passed: ["Nicolás"] }], logged(call, "on_call.saw")
    assert_equal ["Nicolás"], call.commands.find { |sent| sent.type == "state.set" }.data[:state][:passed]
  end

  # A class that changed since the last conversation may not take its state: the call opens all the same.
  def test_a_state_the_class_no_longer_takes_opens_the_call_on_its_own_and_is_said
    @gateway.carries("CA_1", { passed: ["Nicolás"] })
    refusing = Mostrador.instance_method(:start_in)
    Mostrador.define_method(:start_in) { |_state| raise ArgumentError, "no stage named closed" }
    call = nil
    _out, said = capture_io { call = written }

    assert_equal [{ passed: [] }], logged(call, "on_call.saw")
    assert_includes said, "CA_1: opens without the state of the conversation it carries on: no stage named closed"
  ensure
    Mostrador.define_method(:start_in, refusing)
  end

  def test_a_spoken_call_opens_on_its_own_state_and_asks_for_none
    @gateway.carries("CA_1", { passed: ["Nicolás"] })
    call = @gateway.call_started(id: "CA_1", channel: "phone", medium: "voice")

    assert_equal [{ passed: [] }], logged(call, "on_call.saw")
  end

  def test_on_end_is_handed_the_conversation_to_read_and_the_schema_is_sent_as_given
    @gateway.reads({ data: { interested: true, property: "Quinquela Martín 1200" } })
    call = written
    call.ended(reason: "timeout")

    assert_equal [{ call: "CA_1", asked: { schema: INTEREST, instructions: "Interest in one property." } }], @gateway.read
    assert_equal "Quinquela Martín 1200", call.state[:interest]
  end

  # The gateway seals the call once it is told the hook ran: what the hook wrote has to reach it first.
  def test_what_on_end_wrote_is_sent_before_call_done
    @gateway.reads({ data: { interested: true } })
    call = written
    call.ended(reason: "timeout")

    last = call.commands.select { |sent| %w[state.set call.done].include?(sent.type) }.last(2)
    assert_equal %w[state.set call.done], last.map(&:type)
    assert_equal %w[interest], last.first.data[:changed]
    refute last.first.data.key?(:cause)
  end

  def test_a_reading_refused_fails_on_end_as_a_hook_that_raised_and_call_done_is_still_sent
    @gateway.reads({ data: nil, refused: "QuotaExceeded", message: "the org's messages ran out" })
    call = written
    _out, said = capture_io { call.ended(reason: "timeout") }

    assert_equal [{ hook: "on_end", error: "Pinecall::ExtractRefused", message: "the org's messages ran out" }], logged(call, "hook.failed")
    assert_includes said, "on_end raised"
    assert_equal 1, call.commands.count { |sent| sent.type == "call.done" }
    assert_equal "call.done", call.commands.last.type
  end

  private

  def written = @gateway.call_started(id: "CA_1", channel: "whatsapp", medium: "text")

  def logged(call, name)
    call.commands.select { |sent| sent.type == "call.log" && sent.data[:name] == name }.map { |sent| sent.data[:data] }
  end
end
