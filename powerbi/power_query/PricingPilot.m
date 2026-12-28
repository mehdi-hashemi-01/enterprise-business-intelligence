let
    Payload = Text.Combine({
        "fZVPa1tBDMTv/SzrRdJKWqnHhNJDCBSnOfgYiqGhwQX3D+Tbd9a1Kc/NvqPxj13tzGje7denw2H/Um5/HY/7w5fXu/1rebh7LJ+Oz9+Pzz9fy/3z4ePT86HcHPdP3z783h/ebfc/9i8v+2NhosG+v7nbbCNvNqqFi3c2qi7emxRegaNIsTTRapRsPoN77gbcCjACLIoLCq3AVLRoc+m1WZc2hccYhiEAG0W1FHeajHEfcrNpUbyoWKPaGimmmj5wO9ToRVlbVKIIWj1ZpURRoma1CXeWVThKlhbBBp27sM/hhzEzE2iPVruEyXLo/N9BdhKvIpHj55wdBrKEwG1lUZqwZ0sa2Na8dibXpSX/WKOTI7iWu1JlDZnOcM6FgYVzyEU3tsm5Z6chFBPS2cXSZ/MabTf4s5cMz9p6dJmgl0zAjpCoPVhlrtj2r2/pHJUTwac1VIdrqQxxoW0s2OYX9vMQYbykRKhj2B6y0GCBPg4UQQuskRuyTiuoOiwLEYG7ZjxHdwPV4ukIjYktzX1jVJBcNVRpSp4ndQ3G+8OWZr0xqLNb7USdpuR5TouuteH6WNyecX09F/NEKyC1MkEvO4MOURPEVXN5/9Wpp1GNG1cJbj5HT0qhxAKvQrakzUxVfdyYjgrrjv32oJicetlDoJ69JlrGbPKs82pBrlGipk1yLVWoY6CWDAVcpwOcSwOlaEhVtq60htqpEtV67X2wK2JB10SJ6wigZreVrNrY7JZY19Q+LJgm0IZWTbXhK4IqWMnV6f1ICfbauU/D4rq7tDFqCKdaC1u5f3w/GvoK77fpBpwDgO8jueBDY6GzruDYjbCittGq1RtqYKbUQF0gqvTE+zNzptS4H/8NMlDunlexvsoqnML7xUMqRHDXFVVPFSiKb1FGk9MAfwA="
    }),
    Source = Csv.Document(Binary.Decompress(Binary.FromText(Payload, BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"Channel", type text}, {"CurrencyKey", Int64.Type}, {"SKU", type text}, {"Priority", Int64.Type}, {"MinGain", type number}, {"BreakEven", Int64.Type}}, "en-US")
in
    Typed
