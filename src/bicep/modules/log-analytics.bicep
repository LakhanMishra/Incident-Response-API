param baseName string

resource la 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: 'incident-law'
  location: 'East Asia'
  properties: {
    retentionInDays: 30
  }
}

output workspaceId string = la.id
