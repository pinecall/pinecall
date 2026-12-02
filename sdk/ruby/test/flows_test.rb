# frozen_string_literal: true

require "test_helper"
require "flows/kept_app"

# A flow: its block run against the journal the gateway keeps, one stretch at a time.
class FlowsTest < Minitest::Test
  # You remind patients of their visit.
  class Reminder < Pinecall::Agent; end

  SLUG_OF = ->(agent) { agent == Reminder ? "brightside-reminder" : nil }

  def setup
    @kept = KeptApp.new
    @door = @kept.door
  end

  def teardown = @kept.stop

  def test_a_flow_is_a_name_and_a_block_and_a_length_of_time_a_number_and_its_unit
    assert_raises(Pinecall::DeclarationRefused) { Pinecall.flow("Remind Visit") { nil } }
    assert_raises(Pinecall::DeclarationRefused) { Pinecall.flow("remind-visit") }
    assert_equal [45, 1800, 7200, 86_400], %w[45s 30m 2h 1d].map { |one| Pinecall::Flow.seconds_of(one) }
  end

  def test_a_flow_is_started_once_for_one_key
    remind = Pinecall.flow("remind-visit") { nil }
    first = remind.started(@door, "visit-7", { id: 7 })

    assert_equal first[:id], remind.started(@door, "visit-7", { id: 7 })[:id]
    assert_equal 1, @kept.runs.length
  end

  def test_a_run_is_left_at_a_sleep_and_goes_on_from_it_once_woken
    said = []
    remind = Pinecall.flow("remind-visit") do |visit, step|
      said << "before"
      step.sleep_until(visit[:at], before: "24h")
      said << "after"
    end
    run = remind.started(@door, "visit-7", { at: "2026-11-14T09:30:00Z" })

    assert_equal "parked", remind.advance(@door, run, SLUG_OF).status
    assert_equal "sleeping", @kept.runs[run[:id]][:status]
    assert_equal({ until: "2026-11-13T09:30:00Z" }, @kept.runs[run[:id]][:steps].first[:asked])
    @kept.wake(run[:id], nil)

    assert_equal "done", remind.advance(@door, remind.started(@door, "visit-7", {}), SLUG_OF).status
    assert_equal %w[before before after], said
  end

  def test_an_effect_runs_once_and_is_read_back_after
    sent = []
    remind = Pinecall.flow("remind-visit") do |_visit, step|
      step.run { (sent << 1).length }
      step.sleep("2h")
    end
    remind.advance(@door, remind.started(@door, "visit-7", {}), SLUG_OF)
    @kept.wake("run_1", nil)
    remind.advance(@door, remind.started(@door, "visit-7", {}), SLUG_OF)

    assert_equal [1], sent
  end

  def test_a_call_step_dials_as_the_agents_slug_and_reads_how_it_ended
    ended = []
    remind = Pinecall.flow("remind-visit") { |visit, step| ended << step.call(visit[:phone], Reminder, instruction: "Remind them.") }
    @kept.refuses = { answered: false, refused: "Forbidden", message: "a stranger" }

    assert_equal "done", remind.advance(@door, remind.started(@door, "visit-7", { phone: "+59899000001" }), SLUG_OF).status
    assert_equal({ agent: "brightside-reminder", to: "+59899000001", instruction: "Remind them." }, @kept.runs["run_1"][:steps].first[:asked])
    assert_equal "Forbidden", ended.first.refused
  end

  def test_a_text_step_writes_as_the_agents_slug_and_reads_what_it_came_to
    sent = []
    remind = Pinecall.flow("remind-visit") do |visit, step|
      sent << step.text(visit[:phone], Reminder, "Your cleaning is tomorrow at 9:30.", from: "+14155550134")
      @kept.texted = { sent: false, refused: "Forbidden", message: "they stopped" }
      sent << step.text(visit[:phone], Reminder, "One more thing.")
    end

    assert_equal "done", remind.advance(@door, remind.started(@door, "visit-7", { phone: "+59899000001" }), SLUG_OF).status
    asked = { agent: "brightside-reminder", to: "+59899000001", text: "Your cleaning is tomorrow at 9:30.", from: "+14155550134" }
    assert_equal asked, @kept.runs["run_1"][:steps].first[:asked]
    assert_equal [true, "call_text", "+14155550134"], [sent.first.sent, sent.first.call, sent.first.from]
    assert_equal [false, "Forbidden"], [sent.last.sent, sent.last.refused]
  end

  def test_a_text_on_whatsapp_says_its_channel_and_reads_the_sandboxs_answer
    @kept.texted = { sent: true, simulated: true, call: "call_text", from: "+14155550134" }
    sent = []
    follow = Pinecall.flow("follow-up") { |contact, step| sent << step.text(contact[:phone], Reminder, "Did you see it?", channel: "whatsapp") }

    assert_equal "done", follow.advance(@door, follow.started(@door, "contact-7", { phone: "+59899000001" }), SLUG_OF).status
    asked = { agent: "brightside-reminder", to: "+59899000001", text: "Did you see it?", channel: "whatsapp" }
    assert_equal asked, @kept.runs["run_1"][:steps].first[:asked]
    assert_equal [true, true], [sent.first.sent, sent.first.simulated]
  end

  def test_an_extract_step_reads_words_with_no_agent_and_raises_a_refusal
    read = []
    shape = { type: "object", properties: { phone: { type: "string" }, name: { type: "string" } } }
    notice = Pinecall.flow("notice") do |mail, step|
      read << step.extract(mail[:text], shape, instructions: "Who asked.")
      @kept.extracted = { data: nil, refused: "Forbidden", message: "google is not lent" }
      step.extract(mail[:text], shape, model: "google/gemini-3.5-flash-lite")
    end

    advanced = notice.advance(@door, notice.started(@door, "mail-7", { text: "Hay una nueva consulta de Soledad." }), SLUG_OF)
    assert_equal "failed", advanced.status
    assert_includes advanced.error, "google is not lent"
    assert_equal [{ phone: "+541131258777", name: "Soledad" }], read
    first, second = @kept.runs["run_1"][:steps].map { |step| step[:asked] }
    assert_equal [false, "Who asked."], [first.key?(:agent), first[:instructions]]
    assert_equal "google/gemini-3.5-flash-lite", second[:model]
    assert_equal "Forbidden", Pinecall::Flow::ExtractRefused.new("Forbidden", "x").refused
  end

  def test_a_template_is_tried_again_while_what_refused_it_may_pass_and_the_run_keeps_what_it_returned
    remind = Pinecall.flow("remind-visit") do |visit, step|
      step.template(visit[:phone], Reminder, "visit_reminder", language: "en_US", tries: [3, "10m"]).sent ? "written to" : "nothing left"
    end
    @kept.templated = { sent: false, refused: "Conflict", message: "nobody holds the agent", transient: true }

    assert_equal "parked", remind.advance(@door, remind.started(@door, "visit-7", { phone: "+59899000001" }), SLUG_OF).status
    assert_equal %w[template sleep], @kept.runs["run_1"][:steps].map { |step| step[:kind] }
    @kept.templated = { sent: false, refused: "UpstreamError", message: "not on WhatsApp", transient: false }
    @kept.wake("run_1", nil)
    assert_equal "done", remind.advance(@door, remind.started(@door, "visit-7", {}), SLUG_OF).status
    assert_equal [%w[template sleep template], "nothing left"], [@kept.runs["run_1"][:steps].map { |step| step[:kind] }, @kept.runs["run_1"][:result]]
  end

  def test_a_key_is_seen_once_another_run_that_stands_marked_it
    answers = []
    notice = Pinecall.flow("notice") { |lead, step| answers << step.seen("#{lead[:phone]} DAP5899325", within: "30d") }
    runs = %w[mail-1 mail-2 mail-3].map { |key| notice.started(@door, key, { phone: "+5491131258777" }) }

    runs.first(2).each { |run| notice.advance(@door, run, SLUG_OF) }
    @kept.runs[runs.first[:id]][:status] = "failed"
    notice.advance(@door, runs.last, SLUG_OF)

    assert_equal [false, true, false], answers
    assert_equal({ key: "+5491131258777 DAP5899325", within_s: 2_592_000 }, @kept.runs[runs[1][:id]][:steps].first[:asked])
  end

  def test_a_note_is_left_for_a_contact_as_it_is_written
    notice = Pinecall.flow("notice") do |lead, step|
      step.note(lead[:phone], "aviso", { codigo: "DAP3705152", escribio_primero: true }, for: "30d")
    end
    run = notice.started(@door, "mail-1", { phone: "+5491155550199" })
    notice.advance(@door, run, SLUG_OF)

    step = @kept.runs[run[:id]][:steps].first
    assert_equal "note", step[:kind]
    assert_equal({ to: "+5491155550199", key: "aviso", data: { codigo: "DAP3705152", escribio_primero: true }, for_s: 2_592_000 },
                 step[:asked])
  end

  def test_a_template_step_sends_as_the_agents_slug_and_reads_the_sandboxs_answer_and_metas_id
    sent = []
    remind = Pinecall.flow("remind-visit") do |visit, step|
      sent << step.template(visit[:phone], Reminder, "visit_reminder", language: "en_US", variables: ["Ana", "9:30"])
      @kept.templated = { sent: true, simulated: false, message_id: "wamid.1", from: "+14155550134", call: "call_7" }
      sent << step.template(visit[:phone], Reminder, "visit_reminder", language: "en_US", text: "Hi Ana, your cleaning is tomorrow.")
    end

    assert_equal "done", remind.advance(@door, remind.started(@door, "visit-7", { phone: "+59899000001" }), SLUG_OF).status
    asked = { agent: "brightside-reminder", to: "+59899000001", template: "visit_reminder", language: "en_US", variables: ["Ana", "9:30"] }
    assert_equal asked, @kept.runs["run_1"][:steps].first[:asked]
    assert_equal [true, true, nil], [sent.first.sent, sent.first.simulated, sent.first.message_id]
    assert_equal [true, false, "wamid.1", "call_7"], [sent.last.sent, sent.last.simulated, sent.last.message_id, sent.last.call]
    assert_equal "Hi Ana, your cleaning is tomorrow.", @kept.runs["run_1"][:steps].last[:asked][:text]
  end

  def test_a_step_the_gateway_could_not_write_leaves_the_run_as_it_was
    remind = Pinecall.flow("remind-visit") { |_visit, step| step.sleep("1h") }
    run = remind.started(@door, "visit-7", {})
    @kept.down = "the database is away"

    assert_raises(Pinecall::Flow::StepUnwritten) { remind.advance(@door, run, SLUG_OF) }
    assert_equal "ready", @kept.runs[run[:id]][:status]
  end

  def test_an_event_cancels_the_waiting_runs_it_names
    remind = Pinecall.flow("remind-visit") { |_visit, step| step.sleep("1h") }
    remind.cancel_on("visit.cancelled") { |gone, visit| gone[:id] == visit[:id] }
    %w[7 8].each { |id| remind.advance(@door, remind.started(@door, "visit-#{id}", { id: id.to_i }), SLUG_OF) }

    assert_equal 1, remind.cancelled(@door, "visit.cancelled", { id: 7 })
    assert_equal %w[cancelled sleeping], @kept.runs.values.map { |run| run[:status] }
  end
end
