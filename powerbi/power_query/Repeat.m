let
    Payload = Text.Combine({
        "Tc4xDsIwDIXhvWfxEDuOk8yABGtvECQLKkUparuU0+OKIV0/We/35V1a0wr3eZm+c7uWfYVbnV7TsyqM+tGyDY+26dJ0A+8AY6YAXqSrmEpMCcS7rtk0SGBIGbtiMiZOGdAznZYlgF1HQE5uGHXVWnU5gsEJhC4WY8pnyX9B7nRUmCL4KKctS5D9TojDDw=="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Channel", type text}, {"HorizonDays", Int64.Type}, {"Eligible", Int64.Type}, {"Repeat", Int64.Type}}, "en-US")
in
    Typed
