Rails.application.routes.draw do
  root 'calls#index'
  post '/calls', to: 'calls#create'

  get '/ai', to: 'ai#prompt'
  post '/ai/execute', to: 'ai#execute'
end
