require 'twilio-ruby'

class CallsController < ApplicationController
  def index
    @call_logs = CallLog.order(created_at: :desc)
  end

  def create
    numbers = params[:numbers].split("\n").map(&:strip).reject(&:empty?)

    account_sid = ENV['TWILIO_SID'] || ENV['TWILIO_ACCOUNT_SID']
    auth_token  = ENV['TWILIO_TOKEN'] || ENV['TWILIO_AUTH_TOKEN']
    from_number = ENV['TWILIO_NUMBER'] || ENV['TWILIO_FROM_NUMBER']

    unless account_sid && auth_token && from_number
      missing = []
      missing << 'TWILIO_SID/TWILIO_ACCOUNT_SID' unless account_sid
      missing << 'TWILIO_TOKEN/TWILIO_AUTH_TOKEN' unless auth_token
      missing << 'TWILIO_NUMBER/TWILIO_FROM_NUMBER' unless from_number
      redirect_to root_path, alert: "Missing environment variables: #{missing.join(', ')}" and return
    end

    client = Twilio::REST::Client.new(account_sid, auth_token)

    numbers.each do |num|
      begin
        client.calls.create(
          from: from_number,
          to: num,
          twiml: '<Response><Say>Hello! This is a test call from Autodialer App.</Say></Response>'
        )
        CallLog.create(phone_number: num, status: 'Picked')
      rescue => e
        CallLog.create(phone_number: num, status: 'Failed')
      end
      sleep 2 # small delay between calls
    end

    redirect_to root_path, notice: "Calls initiated successfully!"
  end
end
