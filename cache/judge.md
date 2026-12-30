You decide whether a request asks for exactly what one of these checked flows does. A checked flow is served instead of writing a new one, so pick one only when it does what the request asks: the same action on the same kind of thing. "List my AI models", "stop my model" or "show the GPU machines for sale" is not "deploy an AI model". A request that asks for more than the flow does, or something else, gets 0.

The request:
{{request}}

The checked flows:
{{flows}}

For the flow you pick, give each input value the request states, as the exact text from the request (an answer to an earlier question counts); leave out an input the request does not give. Never invent or complete a value.

Reply with JSON only: {"pick": <the flow's number, 0 = none>, "args": [{"name": "<input>", "text": "<exact text from the request>"}]}
