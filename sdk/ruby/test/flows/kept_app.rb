# frozen_string_literal: true

require "socket"

# A gateway's flows doors in memory, served on 127.0.0.1: the runs and events of one app.
class KeptApp
  WAITS = { "sleep" => "sleeping", "wait" => "waiting", "call" => "calling" }.freeze
  APP = "brightside"

  attr_reader :runs, :events, :heard, :asked, :schedules
  attr_accessor :refuses, :texted, :templated, :extracted, :staged, :down, :refuses_schedules, :away

  def initialize
    @runs = {}
    @keys = {}
    @events = []
    @heard = []
    @asked = []
    @refuses = nil
    # What a text step is answered: it is over as it is written.
    @texted = { sent: true, call: "call_text", from: "+14155550134" }
    @templated = { sent: true, simulated: true, message_id: nil, from: nil }
    @extracted = { data: { phone: "+541131258777", name: "Soledad" } }
    @marks = {}
    @staged = 202
    @down = nil
    # The set of schedules the app declared last; a refusal of the next set, when given.
    @schedules = nil
    @refuses_schedules = nil
    # How many asks for work are answered 503 before the gateway is back.
    @away = 0
    @server = TCPServer.new("127.0.0.1", 0)
    @thread = Thread.new { serve }
  end

  def door = Pinecall::Client::AppWork::Door.new(url: "http://127.0.0.1:#{@server.addr[1]}", api_key: "pk_test", env: nil, app: APP)

  def stop
    @thread.kill
    @server.close
  end

  # The step the run waits on comes to `result`, and the run is ready again.
  def wake(run, result)
    kept = @runs.fetch(run)
    step = kept[:steps].find { |one| !one[:over] }
    step[:over] = true
    step[:result] = result
    kept[:status] = "ready"
  end

  # Keep an event for the app, as its own backend sends one.
  def send_event(name, data)
    @events << { id: @events.length + 1, name:, data: }
    @events.length
  end

  private

  def serve
    loop { Thread.new(@server.accept) { |socket| answer(socket) } }
  rescue IOError, Errno::EBADF
    nil
  end

  def answer(socket)
    method, target, = socket.gets.split
    headers = {}
    while (header = socket.gets) && header !~ /\A\r?\n\z/
      name, _, value = header.partition(":")
      headers[name.strip.downcase] = value.strip
    end
    length = headers["content-length"].to_i
    body = length.positive? ? JSON.parse(socket.read(length), symbolize_names: true) : {}
    status, said = answered(method, URI.parse(target), body)
    text = said.nil? ? "" : JSON.generate(said)
    socket.write("HTTP/1.1 #{status} X\r\ncontent-type: application/json\r\ncontent-length: #{text.bytesize}\r\nconnection: close\r\n\r\n#{text}")
  ensure
    socket.close
  end

  def answered(method, uri, body)
    if uri.path.end_with?("/stages")
      @asked << "POST #{uri.path} #{JSON.generate(body)}"
      return [@staged, { call: "CA_1" }]
    end
    path = uri.path.delete_prefix("/v1/apps/#{APP}")
    @asked << "#{method} #{path}"
    parts = path.split("/").reject(&:empty?)
    return declared(body) if path == "/schedules"
    return restarting if path == "/work" && @away.positive?
    return [200, { events: @events.reject { |one| @heard.include?(one[:id]) }, runs: @runs.values.select { |run| run[:status] == "ready" }.map { |run| deep(run) } }] if path == "/work"
    return [204, (@heard << parts[1].to_i) && nil] if parts[0] == "events"
    return started(body) if path == "/runs" && method == "POST"
    return listed(uri) if path == "/runs"

    run = @runs[parts[1]]
    return [404, { detail: "no such run" }] if run.nil?
    return [200, deep(run)] if parts.length == 2

    case parts[2]
    when "end" then run.merge!({ status: body[:status], result: body[:result] }.compact)
    when "cancel" then run[:status] = "cancelled"
    when "steps"
      return [503, { detail: @down }] unless @down.nil?

      step(run, body)
    end
    [200, run.merge(steps: [])]
  end

  def declared(body)
    return [400, { detail: @refuses_schedules }] unless @refuses_schedules.nil?

    @schedules = body
    [200, { schedules: [] }]
  end

  def restarting
    @away -= 1
    [503, { detail: "the gateway is restarting" }]
  end

  def started(body)
    key = "#{body[:flow]}:#{body[:key]}"
    return [201, @runs[@keys[key]]] if @keys.key?(key)

    run = { id: "run_#{@runs.length + 1}", flow: body[:flow], input: body[:input], status: "ready", steps: [] }
    @runs[run[:id]] = run
    @keys[key] = run[:id]
    [201, run]
  end

  def listed(uri)
    query = URI.decode_www_form(uri.query.to_s).to_h
    [200, { runs: @runs.values.select { |run| run[:flow] == query["flow"] && run[:status] == query["status"] }.map { |run| run.merge(steps: []) } }]
  end

  def step(run, body)
    kind = body[:kind]
    step = { seq: body[:seq], kind:, asked: body[:asked] || {}, over: false, result: nil }
    if %w[run emit].include?(kind)
      step.merge!(over: true, result: body[:result])
    elsif kind == "call" && !@refuses.nil?
      step.merge!(over: true, result: @refuses)
    elsif kind == "text"
      step.merge!(over: true, result: @texted)
    elsif kind == "template"
      step.merge!(over: true, result: @templated)
    elsif kind == "extract"
      step.merge!(over: true, result: @extracted)
    elsif kind == "seen"
      holder = @marks[step[:asked][:key]]
      stands = !holder.nil? && holder != run[:id] && @runs[holder][:status] != "failed"
      @marks[step[:asked][:key]] = run[:id] unless stands
      step.merge!(over: true, result: { seen: stands, at: nil })
    elsif kind == "note"
      step.merge!(over: true, result: { noted: true, until: "2026-12-30T11:00:00+00:00" })
    else
      run[:status] = WAITS.fetch(kind)
    end
    send_event(step[:asked][:name], step[:asked][:data]) if kind == "emit"
    run[:steps] << step
  end

  def deep(run) = JSON.parse(JSON.generate(run), symbolize_names: true)
end
