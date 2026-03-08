from flask import Flask, request, jsonify
import requests
import json
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder
import os
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Configuration
KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
URL_BIO = "https://clientbp.ggblueshark.com/UpdateSocialBasicInfo"

# Initialize protobuf
_sym_db = _symbol_database.Default()
DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(b'\n\ndata.proto\"\xbb\x01\n\x04\x44\x61ta\x12\x0f\n\x07\x66ield_2\x18\x02 \x01(\x05\x12\x1e\n\x07\x66ield_5\x18\x05 \x01(\x0b\x32\r.EmptyMessage\x12\x1e\n\x07\x66ield_6\x18\x06 \x01(\x0b\x32\r.EmptyMessage\x12\x0f\n\x07\x66ield_8\x18\x08 \x01(\t\x12\x0f\n\x07\x66ield_9\x18\t \x01(\x05\x12\x1f\n\x08\x66ield_11\x18\x0b \x01(\x0b\x32\r.EmptyMessage\x12\x1f\n\x08\x66ield_12\x18\x0c \x01(\x0b\x32\r.EmptyMessage\"\x0e\n\x0c\x45mptyMessageb\x06proto3')
_globals = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR, _globals)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'data1_pb2', _globals)
if _descriptor._USE_C_DESCRIPTORS == False:
    DESCRIPTOR._options = None
    _globals['_DATA']._serialized_start = 15
    _globals['_DATA']._serialized_end = 202
    _globals['_EMPTYMESSAGE']._serialized_start = 204
    _globals['_EMPTYMESSAGE']._serialized_end = 218
Data = _sym_db.GetSymbol('Data')
EmptyMessage = _sym_db.GetSymbol('EmptyMessage')

@app.route('/')
def home():
    return jsonify({
        'status': 'online',
        'message': 'Free Fire Bio Changer API',
        'usage': {
            'endpoint': '/update-bio',
            'parameters': {
                'jwttoken': 'Your JWT token (required)',
                'bio': 'Your bio text (required)',
                'version': 'Free Fire version (optional, default: OB52)'
            },
            'example': '/update-bio?jwttoken=YOUR_TOKEN&bio=Hello+World&version=OB52'
        }
    })

@app.route('/update-bio', methods=['GET'])
def update_bio():
    try:
        # Get parameters from URL query string
        jwt_token = request.args.get('jwttoken')
        bio_text = request.args.get('bio')
        freefire_version = request.args.get('version', 'OB52')
        
        # Validate required parameters
        if not jwt_token:
            return jsonify({
                'success': False,
                'error': 'JWT token is required. Use ?jwttoken=YOUR_TOKEN'
            }), 400
            
        if not bio_text:
            return jsonify({
                'success': False,
                'error': 'Bio text is required. Use ?bio=YOUR_BIO'
            }), 400
        
        # Log the request (without sensitive data)
        app.logger.info(f"Processing bio update request for version: {freefire_version}")
        
        # Create and encrypt the data
        data = Data()
        data.field_2 = 17
        data.field_5.CopyFrom(EmptyMessage())
        data.field_6.CopyFrom(EmptyMessage())
        data.field_8 = bio_text
        data.field_9 = 1
        data.field_11.CopyFrom(EmptyMessage())
        data.field_12.CopyFrom(EmptyMessage())
        
        data_bytes = data.SerializeToString()
        padded_data = pad(data_bytes, AES.block_size)
        
        cipher = AES.new(KEY, AES.MODE_CBC, IV)
        encrypted_data = cipher.encrypt(padded_data)
        
        # Prepare headers
        headers = {
            "Expect": "100-continue",
            "Authorization": f"Bearer {jwt_token}",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": freefire_version,
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F Build/RP1A.200720.012)",
            "Host": "clientbp.ggblueshark.com",
            "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip"
        }
        
        # Send request to Free Fire server
        response = requests.post(URL_BIO, headers=headers, data=encrypted_data)
        
        # Check response
        if response.status_code == 200:
            return jsonify({
                'success': True,
                'status_code': response.status_code,
                'message': f'Bio updated successfully!',
                'bio': bio_text,
                'version': freefire_version
            })
        else:
            return jsonify({
                'success': False,
                'status_code': response.status_code,
                'error': f'Failed to update bio. Server returned status code: {response.status_code}',
                'response': response.text[:200]  # First 200 chars of response
            }), response.status_code
            
    except Exception as e:
        app.logger.error(f"Error processing request: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)