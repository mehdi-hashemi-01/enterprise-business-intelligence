let
    Payload = Text.Combine({
        "fZJBUsMwDEX3nEIHKNN2AZQlw4odQw+QMbZINXWlIstlwulRmhbaFFgm/+v769mPK4zrydKC1XL1xIbKaFCkakRQ+YAolW3y/LBc/siiCRUyMcIaO6hM7xUHzwsWzNnV3yO+5X8iomw2wrBFJUmnwyFnKCFjga1KqtH60QKbYHE1dnhTJRPtLjyxqiLHbhpXgRkzbGVbczDyMykhG8WQwQQcSoswuxnGjl9DftM3LyNlv1NzUvhb8fWsNEVyGglOs9kHjv4fFvSwMs5qVUpp3PBGYylR2Z/ehM1FiQXEYNgeifylKe6QK05P83uqR2oXOIeI+Qxea+c3GmWH6n/OxDmsROlT+OzY+cKJtYHpc4DvT+Vf/XJld2BQJm6LF4/CkTLtzYPrtabWn+suKAXuH+PBc457fuutOVE/5zf/XsXCwUDsNOxXZjfwI/q4qeTz1Du4n12n0MEb9bFWlXs2Iw9j64V36NuRM7Ju0L8A"
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Check", type text}, {"Status", type text}}, "en-US")
in
    Typed
