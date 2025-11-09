param baseName string

resource st 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: 'incidentsstorageacct'
  location: 'East Asia'
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
}

output accountUrl string = 'https://incidentsstorageacct.blob.core.windows.net'
