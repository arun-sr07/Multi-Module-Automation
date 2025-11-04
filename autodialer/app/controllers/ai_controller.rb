require 'twilio-ruby'

class AiController < ApplicationController
  def prompt
  end

  def execute
    command = params[:command]
    number = command[/\d{10,}/]

    if number
      begin
        account_sid = ENV['TWILIO_SID'] || ENV['TWILIO_ACCOUNT_SID']
        auth_token  = ENV['TWILIO_TOKEN'] || ENV['TWILIO_AUTH_TOKEN']
        from_number = ENV['TWILIO_NUMBER'] || ENV['TWILIO_FROM_NUMBER']

        unless account_sid && auth_token && from_number
          missing = []
          missing << 'TWILIO_SID/TWILIO_ACCOUNT_SID' unless account_sid
          missing << 'TWILIO_TOKEN/TWILIO_AUTH_TOKEN' unless auth_token
          missing << 'TWILIO_NUMBER/TWILIO_FROM_NUMBER' unless from_number
          @message = "Missing environment variables: #{missing.join(', ')}"
          return render :prompt
        end

        client = Twilio::REST::Client.new(account_sid, auth_token)
        client.calls.create(
          from: from_number,
          to: number,
          twiml: '<Response><Say>Hello! This is an AI-triggered call from the Autodialer app.</Say></Response>'
        )
        CallLog.create(phone_number: number, status: 'Picked')
        @message = "✅ Call placed successfully to #{number}"
      rescue => e
        CallLog.create(phone_number: number, status: 'Failed')
        @message = "❌ Failed to place call to #{number}"
      end
    else
      @message = "⚠️ Could not understand your command. Try: 'Make a call to 1800123456'"
    end

    render :prompt
  end
end
