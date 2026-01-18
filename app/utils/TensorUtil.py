import torch

def convertWeightsToTensor(weightRecord) -> dict:
    client_state_dict_list = []
   
    for weight in weightRecord: 
        raw_weights = weight["weights"]
        raw_bias = weight["bias"]
        num_sample = weight["num_data"]

        weight_tensor = torch.tensor(raw_weights, dtype=torch.float32) 
        bias_tensor = torch.tensor(raw_bias, dtype=torch.float32)

        partial_state_dict = {
            "classifier.1.weight": weight_tensor,
            "classifier.1.bias": bias_tensor
        }

        client_state_dict_list.append((partial_state_dict, num_sample))

    return client_state_dict_list

