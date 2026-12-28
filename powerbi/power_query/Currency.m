let
    Payload = Text.Combine({
        "cy4tKkrNS670Tq3UcYayucx0HENduAwtdZwdXbiMLHVcXH25jM10XEODuIwtddyC3LgsLXTcnQK4DA0MdEKDXbgA"
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"CurrencyKey", Int64.Type}, {"Currency", type text}}, "en-US")
in
    Typed
