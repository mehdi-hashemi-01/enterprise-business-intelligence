let
    Payload = Text.Combine({
        "Vc3PCoJAEMfxe0+xDzAs+0c3r5IdggTRovNiAwrbCDtz6e3TiKjj8PvwncMUiTBBi5LnEdrlvh63ujt2mEckgQuytAvJxLsTCWZCgSvNwnCOLOqxTRC0t6EsCyh+0NAojgl5bUdSHqzTlXfWbapHxpQwf1IDRl4oJlX3YEtdmb1x5o99Y++vT4wZrNHBu1Bt8AU="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Channel", type text}, {"Metric", type text}, {"Model", type text}, {"WAPEPercent", type number}, {"TestMonths", Int64.Type}}, "en-US")
in
    Typed
