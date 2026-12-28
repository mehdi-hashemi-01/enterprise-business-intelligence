let
    Payload = Text.Combine({
        "bVRLrhNBDNxzFiO1v+3es2EBSEgc4AkieJs8iQQkbk95MkDGQZHSM22XXVXtnncv5+s3+nR+vl7enm/rhx9Xen/6+nR9/nn6ePr88v3Lhf6sb55+XV7JYH49mLAKCa9JizhnBinvQaGcxGY0iGNFkuQeUWJHpqxhAHUc9jQEKbOQyTlIxx5zUllCromu0pEoOYuOjkckCIIKDxv00DFJE2BdAcKzRyFM0kqJbyLvyzIeFe2UgWBuUGyIg64YWGWHCoVq0pxi2DxApaxlXiDLLCvIuMchnpUWqJE6WPs0GLoHYbA5lLhDkayONYKelIW+88BKymH2YYvC8afaoVA5hTTKa+/YWT4scqtzelCUlGuT4mBqPYqOokEesW6M7yvD5u09xePG+R4Lm32haJiBgXQsrOdiMxQ5ejRSN6NnCHRF4nlGj0Ot1QykCBqvPAyzltfiXpygC8L4oQGaJs4ZJxLI5SM/LccltDrYmkhox6XluS04sAK3Qlw7HpMtNQKYbcybzQ6vwQNFJJjDW5eesCpkqIspqg7cOqA3ZqIuqhvYSfQKpdkdRJCQsGZmr4AryxDnLuOBgW3fkbru+IwMmtajQmP73RtvZfy+fcy2v9v/GFi5/N/s6Nm/AQ=="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Month", type text}, {"UnitsIn", Int64.Type}, {"UnitsOut", Int64.Type}, {"NegativeRecords", Int64.Type}, {"Records", Int64.Type}, {"Days", Int64.Type}}, "en-US")
in
    Typed
