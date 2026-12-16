exports.handler = async (event, context) => {
  return {
    statusCode: 200,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ 
      method: event.httpMethod,
      path: event.path,
      message: 'Function works!',
      timestamp: new Date().toISOString()
    })
  };
};