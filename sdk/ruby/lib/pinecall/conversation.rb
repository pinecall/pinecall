# frozen_string_literal: true

require "delegate"

module Pinecall
  # The conversation `on_end` is handed: the call, everything a `CallWorld` answers, and a model's reading
  # of the whole of it.
  class Conversation < SimpleDelegator
    # `extracting` asks the gateway for a reading of this call; supplied by the bridge.
    def initialize(call, &extracting)
      super(call)
      @extracting = extracting
    end

    # Have a model read the conversation, the earlier ones it carried on included, into an object:
    # `conversation.extract(schema, instructions: "Interest in one property, never a greeting.")`.
    # `schema` is a JSON Schema of an object; `model:` is `vendor/model` (unsaid, the platform's own). The
    # request counts as one written turn of the org. Raises `ExtractRefused` when nothing could read it.
    def extract(schema, instructions: nil, model: nil)
      ExtractRefused.data_of(@extracting.call({ schema:, instructions:, model: }.compact) || {})
    end
  end
end
