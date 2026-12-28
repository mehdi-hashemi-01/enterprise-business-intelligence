let
    Payload = Text.Combine({
        "lZXRbtswDEXf+xX5AFcgRYmUHru2KIZhA7Z9gZGqXdDUDhy7aP5+lFdnThsnboK8hFfO5REv82VdL5+Km7Qpm/Y5Ve1dU3ebb2lX3L5uUrVNxXXXNKla7vJ372Q/yud0QQUW5KO3ZCLkV8HFdd1s6qZsc9UWDCBEhuWtevuall27ekmLu1Slplwvyup+cXX/vKpW21aPrepKD3IhLgJGA+Ht4K+0TWWz/NPrb9JLWtebbEbFUlxi9GJksPC7XKdtL/xeNk+pXVWPF6hWg4OoVgF7HcaRV1SvWvWOjMhQnmUW9QeZBcGZsH/wpFtUt2hdMAEG7TG3Vt0iCUXWtvxHuzajDS4gGvicXT2nBgSJnXF81q/NftGzgZN+8yCgF4nOGXsEbx4FiRLEGqRP+c2zgKTIrDMUz/rN08ARDJ7FS6T3DQZsLyR+RxfBkhWDbijPpKskGAW9YR5Ofq1e1Frd7NRBVT6mN7BO3akSTKBBqfXuoVy2XfPPpS+8tRofwUHxsyvXq3a3uNpuu6aslqm/UHIBMvl9Lyfv81Iis2EYxFMXGjGQ5RGCw/u0ITjHwxDR7GzrG8XpYBOdJERKyMboPAxb4AMhUkLMUfcE0jShfoRQbAAZsT69UHwMblgoNL1RLHu20e7ToZ/DnYJ6gcDj+sylot1bDzpHo6NHMWHGFFA4jqWHnFA5IXOIMtZ8JJV3mWXd6HzQ0ulthpDHyf+XTyXOOWQb+DisPnPo/WEbs0PnvAY2noWVU6fLT0M/DSvHDmPkc7By8BxqBgLNgpWjp3CJ93+WU7By+Dyy09V+HFaOH+rchc9PVs6f0ycTnIXVB1CTGnEaVk6ghcBAp2HlDLpghSTMgpVDqO157/erfALWXw=="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Block", Int64.Type}, {"DepartmentGroupKey", Int64.Type}, {"Expense", type number}, {"CurrencyKey", Int64.Type}, {"DepartmentGroupName", type text}}, "en-US")
in
    Typed
