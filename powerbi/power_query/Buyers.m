let
    Payload = Text.Combine({
        "NYsxCoQwEEX7nGWKDCaz2VYrCwl4gyx+2CIMMomCt98ttPnweO9P36KKSktpHTYeF6xR/jTYie3GFTtKf5wi2/akbtb/TdGJU0jhXkkSiVn47VY01Aqjl2eSIZL4SIN3Pw=="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Channel", type text}, {"MasterBuyers", Int64.Type}, {"ObservedBuyers", Int64.Type}, {"RepeatBuyers", Int64.Type}, {"OneOrderBuyers", Int64.Type}}, "en-US")
in
    Typed
