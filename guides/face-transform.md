# Face Transform in Langflow

The **Face Transform** component requires an Ace Data Cloud application API key with access to the selected API. Use the existing credential input and open **Allowed APIs** on the application if the key limits which operations it can use. The API can return 403 when the account or credential lacks access. [API definitions](https://platform.acedata.cloud/api/v1/services/face-change/?lang=en) · [Applications](https://platform.acedata.cloud/console/applications?utm_source=langflow&utm_medium=referral&utm_campaign=evergreen)

Select **Action** and set the image fields listed below. Use **Additional route parameters** for the listed options, including the required arrays for age and gender.

| Action | API route | Image inputs | Additional route parameters |
| --- | --- | --- | --- |
| `keypoints` | `/face/analyze` | Image URL | Optional `mode`, `face_model_version`, `need_rotate_detection` |
| `beautify` | `/face/beautify` | Image URL | Optional `smoothing`, `whitening`, `face_lifting`, `eye_enlarging` |
| `age` | `/face/change-age` | Image URL | `age_infos`, such as `[{"age": 35}]`. Each target age is 10–80. |
| `gender` | `/face/change-gender` | Image URL | `gender_infos`, such as `[{"gender": 1}]`. Use direction `0` or `1` and an optional `face_rect` with numeric coordinates. |
| `swap` | `/face/swap` | Source face URL and Target image URL | Optional `timeout`, `callback_url`, `async` |
| `cartoon` | `/face/cartoon` | Image URL | Leave empty. |
| `liveness` | `/face/detect-live` | Image URL | Optional `face_model_version` of `3.0`. |

Older age and gender flows can keep their scalar `age` and `gender` parameters. Each scalar is sent as a one-item array. An asynchronous Face Swap may return a pending task ID. Use the configured callback for delivery when submitting a webhook request. After a timeout, check the original request in the Ace Data Cloud console before submitting again. Use images you are authorized to process.
