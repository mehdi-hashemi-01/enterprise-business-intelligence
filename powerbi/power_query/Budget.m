let
    Payload = Text.Combine({
        "TY9NbgIxDIX3c5Yhih07tpcUVV2wQeoJRjRFSAjQ/Ejl9gyTMKk39ntPn51sj+PUXb67Sxraj+nnlMY8bxd/dxvGYi9jdj//7uk6pBK8Vc4O/e33/GaKyO2ru7e7qe/T9fjYp0fDgohAjoKfq41B4tydX6pFD4HUO9YsCUxqCgYsqk6KRELimoqhETvgzAoErenG0Jsnp1xWNRC9WQSsvCjHSvCME8ZVWpB/L40EwVRWiZGksq/fgdnKsgar7AZQ52WwXva+eQI="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"ActualSales", type number}, {"BudgetSales", type number}, {"ActualCost", type number}, {"BudgetCost", type number}, {"ActualExpense", type number}, {"BudgetExpense", type number}, {"ActualProfit", type number}, {"BudgetProfit", type number}, {"ProfitGap", type number}, {"CurrencyKey", Int64.Type}}, "en-US")
in
    Typed
