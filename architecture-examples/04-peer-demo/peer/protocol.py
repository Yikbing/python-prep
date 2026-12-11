def validate(message):
    if not isinstance(message, dict) or not isinstance(message.get('text'), str):
        raise ValueError('Message needs a text string')
    return {'text': message['text']}
