let
    Payload = Text.Combine({
        "nZBNbsIwEIX3c4ocYBYNtAWWKGpZIFVVgQOMkgEsNTaa2Koi9fA4+AfCDrKZNy/vG3u8ZRFljfRr7vGHD8porIzTVnpciXEn3KYElPhlxB7/uLO408pyU2wsWe6CXyxbFlXT+F/xX2QKJiHJ9MyEgYIpVuwvR78P8ZGBV9wY98QGmYK3MOHhDTIF71iRpoZSGXPBHK58ETDDTyFdcyofTswpdT4WBMxxxdKS7nONwdj6ZFSwwKXrhtdQdKO+qVZ7VV8dT2QN5UtaaK30oTHtfRtPG7t+xNiAskT/wRk="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"TerritoryKey", Int64.Type}, {"Region", type text}, {"Country", type text}, {"Group", type text}, {"Territory", type text}}, "en-US")
in
    Typed
