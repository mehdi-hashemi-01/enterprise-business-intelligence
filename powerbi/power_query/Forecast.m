let
    Payload = Text.Combine({
        "jZPRatxADEXf8xX7AZNhJM1opMfSElLIUkjoB5h0yBpcG2xDaL++GtvLZptus36xLrbPle9Inw9N35fO7cs8ts/u29i+tL3bD/18cPfD2P4eqvphb9wNY3luptk9DK/uvn053Hzt5zL2ZXbf+3aeHAagW8DbALWMdq8luAf7aPdzIaaEwYflclGEjzVDilv9IXUtL1IV8ERFuZZKtaSL1CQnqon31Kcvu6npyuUU9qXpd+RUkYxFkZmzy5qF0UNaFICwBvSJqrwKvoXxbzgB5ewRVjgmIsk+5qvhWyYX4AFj8qxHeEwgXhd581im0nVlPAs7bGArt0ieSjMNfdPtPj06Dco+2eElS5gC1LbzmomCV06Z6EPulsZbLmBm9UwLGAKT+qi0iCiq3p6a+D/5eIh0Ts7G8ZhXMlMEHxIvQhOSj8Ln5L+Cfp/HMny/SjNab0ASxQuD2MhpBAaLhDWbAlucYLsTE2m4zuDtzqwGOQmLGEO1IlFsrIP55eqHSEHRttNW4BqHU0AnB9REANGDVobDnLE2bZMOJm00o/2kF0vRHP4A"
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Channel", type text}, {"Metric", type text}, {"Origin", type text}, {"Month", type text}, {"Horizon", Int64.Type}, {"Model", type text}, {"Forecast", type number}, {"Low", type number}, {"High", type number}}, "en-US")
in
    Typed
