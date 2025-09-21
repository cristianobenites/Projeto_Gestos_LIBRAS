import { RestMessageSender } from './adapters/restMessageSender';
import type { IMessageSender } from './domain/ports';

export const makeMessageSender = (): IMessageSender => new RestMessageSender();

export * from './domain/models';
