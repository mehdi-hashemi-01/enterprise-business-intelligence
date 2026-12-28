let
    Payload = Text.Combine({
        "bc1NCsIwFATgvafIAWJ4+U/XWYmgZwjlKYJNQhLB3t5YLFZwtt8w4x+lYBznI87UpymniLHRw5TD2HZ8oCdspIY7Vro3WlqnmbbQ8zafaiPp8nEFRvCBKbHyOWMJ7RavBJ8ZY102rJTSsWWilwC2B9w4A13hq78XWnNt1db/fXA1CGnX1gs="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"CurrencyKey", Int64.Type}, {"Component", type text}, {"Impact", type number}}, "en-US")
in
    Typed
