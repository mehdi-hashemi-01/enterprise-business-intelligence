let
    Payload = Text.Combine({
        "c85IzMtLzeHyzCtJLcpLLeEKSi1OzclJLeICAA=="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=1, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Channel", type text}}, "en-US")
in
    Typed
