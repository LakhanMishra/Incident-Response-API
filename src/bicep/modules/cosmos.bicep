param baseName string

resource acc 'Microsoft.DocumentDB/databaseAccounts@2023-04-15' = {
  name: 'inci-cosmos'
  location: 'East Asia'
  kind: 'GlobalDocumentDB'
  properties: {
    databaseAccountOfferType: 'Standard'
    locations: [
      { locationName: 'East Asia' }
    ]
  }
}

output endpoint string = acc.properties.documentEndpoint
