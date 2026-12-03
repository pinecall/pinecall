# frozen_string_literal: true

require "test_helper"
require_relative "rest_gateway"

# What this client asks of a call it serves: a search, the state it carries on, and a reading of its conversation.
class RestTest < Minitest::Test
  def test_a_search_asks_the_lookup_door_of_the_call_and_answers_its_chunks
    chunk = { path: "horario.md", heading: "Horario", text: "de 9 a 18" }
    gateway = RestGateway.new("POST /v1/calls/CA_1/lookup" => [200, { output: { chunks: [chunk] } }])
    client = Pinecall::Client.new(url: gateway.url, api_key: "pk_test")

    found = client.search("CA_1", "cuándo abren", k: 2)

    assert_equal [chunk], found
    assert_equal({ tool: "search", input: { query: "cuándo abren", k: 2 } }, gateway.asked.first.body)
  ensure
    gateway&.stop
  end

  def test_the_carried_state_is_asked_of_the_calls_door_with_the_key
    gateway = RestGateway.new("GET /v1/calls/CA_1/carried" => [200, { state: { passed: ["Nicolás"] } }])
    client = Pinecall::Client.new(url: gateway.url, api_key: "pk_test", env: "production")

    assert_equal({ passed: ["Nicolás"] }, client.carried_state("CA_1"))
    assert_equal "Bearer pk_test", gateway.asked.first.headers["authorization"]
    assert_equal "production", gateway.asked.first.headers["pinecall-env"]
  ensure
    gateway&.stop
  end

  def test_a_reading_of_the_conversation_posts_what_was_asked_and_answers_what_the_gateway_said
    refused = { data: nil, refused: "Forbidden", message: "google is not lent" }
    gateway = RestGateway.new("POST /v1/calls/CA_1/extract" => [200, refused])
    client = Pinecall::Client.new(url: gateway.url, api_key: "pk_test")
    asked = { schema: { type: "object" }, model: "google/gemini-3.5-flash-lite" }

    assert_equal refused, client.extract_conversation("CA_1", asked)
    assert_equal asked, gateway.asked.first.body
  ensure
    gateway&.stop
  end

  def test_a_call_the_gateway_does_not_serve_here_is_refused_with_its_sentence
    gateway = RestGateway.new("GET /v1/calls/CA_1/carried" => [409, { detail: "the call has ended" }])
    client = Pinecall::Client.new(url: gateway.url, api_key: "pk_test")

    refused = assert_raises(Pinecall::Refused) { client.carried_state("CA_1") }
    assert_equal "409: the call has ended", refused.message
  ensure
    gateway&.stop
  end
end
