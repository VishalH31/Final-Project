import { VerificationResponse } from './types';

const API_BASE_URL = 'http://localhost:8000/v1';

export async function submitVerification(
  scannedPayload: string,
  labelImageBlob?: Blob | null,
  deviceHash?: string
): Promise<VerificationResponse> {
  const formData = new FormData();
  formData.append('scanned_payload', scannedPayload);
  if (deviceHash) {
    formData.append('device_hash', deviceHash);
  }
  if (labelImageBlob) {
    formData.append('image', labelImageBlob, 'label.jpg');
  }

  const response = await fetch(`${API_BASE_URL}/verifications`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: 'Network request failed' }));
    throw new Error(errorData.detail || 'Verification service error');
  }

  return response.json();
}

export async function fetchVerificationById(id: string): Promise<VerificationResponse> {
  const response = await fetch(`${API_BASE_URL}/verifications/${id}`);
  if (!response.ok) {
    throw new Error('Verification record not found');
  }
  return response.json();
}
