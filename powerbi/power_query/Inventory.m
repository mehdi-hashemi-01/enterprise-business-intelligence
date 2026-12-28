let
    Payload = Text.Combine({
        "Nc5LCgIxEATQvafIAXokM6NRl35wI35w9ABt0qOBoSPTHcHb+0ELavEWBdUw3uWWdIVKcCSf+iCwoytqfNDfhyTx4wV2yJ4Emt/q0KeQvQrM25a8UtjQU2AdGbuZPXNU2Wf9e0shIp9yzwLL9KC+UdQsg8qWo8K6orYwmbhq6qCuyxk4674tyzFYsEP7DZw5UBuZgikMJ5OyXlLmYNC/H0Z9Dl4="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"SnapshotDate", type text}, {"Records", Int64.Type}, {"NegativeRecords", Int64.Type}, {"PositiveBalances", Int64.Type}, {"SnapshotProducts", Int64.Type}, {"AffectedKeys", Int64.Type}, {"Final90UnitsOut", Int64.Type}, {"Final90MedianTurns", type number}, {"CoverStatus", type text}}, "en-US")
in
    Typed
